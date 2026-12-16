# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/about/cloud.rst](docs/source/about/cloud.rst)
- [docs/source/about/overview.rst](docs/source/about/overview.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/hterm.rst](docs/source/tutorial/hterm.rst)
- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)

</details>



## Purpose and Overview

This document explains the high-level architecture of ElegantRL, a massively parallel framework for deep reinforcement learning (DRL) implemented in PyTorch. It covers the core components, their interactions, and scalability features that enable training from a single GPU to hundreds of GPUs in a cloud environment. For information about specific algorithms implemented in ElegantRL, see [Algorithms](#3).

ElegantRL follows a modular design with clear separation of concerns between components. The architecture prioritizes parallelism at multiple levels, allowing efficient scaling across computing resources, while maintaining a clean and accessible interface for users.

## Core Components

The architecture of ElegantRL consists of several core components that work together to provide a complete DRL training and deployment solution.

```mermaid
graph TD
    subgraph "Core Components"
        direction TB
        Config["Config\nSystem parameters and defaults"]
        Agent["Agent System\nAlgorithm implementations"]
        TrainSystem["Training System\nExecution control"]
        EnvSystem["Environment System\nSimulation wrappers"]
        ReplayBuffer["Replay Buffer\nExperience storage"]
        Evaluator["Evaluator\nPerformance monitoring"]
    end
    
    Config --> TrainSystem
    Agent --> TrainSystem
    EnvSystem --> TrainSystem
    TrainSystem --> ReplayBuffer
    TrainSystem --> Evaluator

    subgraph "Execution Models"
        SingleProcess["Single Process\nBasic training"]
        MultiProcessing["Multi-Processing\nDistributed training"]
        MultiGPU["Multi-GPU\nHigh-performance training"]
    end
    
    TrainSystem --> SingleProcess
    TrainSystem --> MultiProcessing
    TrainSystem --> MultiGPU
    
    subgraph "Cloud Integration"
        MicroServices["Microservices\nWorker/Learner/Evaluator"]
        Containers["Containerization\nK8s pods"]
        Orchestration["K8s Orchestration\nResource management"]
    end
    
    MultiProcessing --> MicroServices
    MultiGPU --> MicroServices
    MicroServices --> Containers
    Containers --> Orchestration
```

Sources:
- [elegantrl/train/run.py:24-36]()
- [elegantrl/agents/AgentBase.py:15-32]()
- [elegantrl/train/config.py:9-16]()
- [elegantrl/train/replay_buffer.py:11-17]()
- [elegantrl/train/evaluator.py:12-19]()
- [docs/source/about/cloud.rst:22-37]()

## Agent System

The Agent system is built around a base class (`AgentBase`) that defines the core interface for all agent implementations. This design allows for a clean extension mechanism to implement various algorithms while sharing common functionality.

```mermaid
classDiagram
    class AgentBase {
        <<abstract>>
        +explore_env(env, horizon_len)
        +explore_action(state)
        +update_net(buffer)
        +update_objectives(buffer, update_t)
        +optimizer_backward(optimizer, objective)
        +soft_update(target_net, current_net, tau)
        +save_or_load_agent(cwd, if_save)
    }
    
    class ActorBase {
        +forward(state)
        +get_action(state)
    }
    
    class CriticBase {
        +forward(state, action)
        +get_q_values(state, action)
    }
    
    class AgentDQN {
        +explore_action(state)
        +update_objectives(buffer, update_t)
    }
    
    class AgentDoubleDQN {
        +update_objectives(buffer, update_t)
    }
    
    class AgentPPO {
        +_explore_one_env(env, horizon_len)
        +_explore_vec_env(env, horizon_len)
        +get_advantages(states, rewards, undones, unmasks, values)
    }
    
    class AgentSAC {
        +explore_action(state)
        +update_objectives(buffer, update_t)
    }
    
    class AgentTD3 {
        +update_objectives(buffer, update_t)
    }
    
    AgentBase <|-- AgentDQN
    AgentDQN <|-- AgentDoubleDQN
    AgentDoubleDQN <|-- AgentD3QN
    AgentBase <|-- AgentPPO
    AgentPPO <|-- AgentA2C
    AgentBase <|-- AgentSAC
    AgentSAC <|-- AgentModSAC
    AgentBase <|-- AgentTD3
    AgentBase <|-- AgentDDPG
```

### Agent Base Design

The `AgentBase` class provides fundamental functionality for all agent types:

1. **Environment Interaction**: Methods to explore environments, generate actions, and collect experiences
2. **Network Management**: Functions for network updates, optimizer control, and target network synchronization
3. **State Management**: Tracking of agent state and history
4. **Serialization**: Saving and loading model states

Each specific agent implementation extends this base class with algorithm-specific logic, particularly in the `update_objectives` method which implements the learning algorithm.

Sources:
- [elegantrl/agents/AgentBase.py:16-298]()
- [elegantrl/agents/AgentDQN.py:14-31]()
- [elegantrl/agents/AgentPPO.py:12-32]()
- [elegantrl/agents/AgentSAC.py:17-32]()
- [elegantrl/agents/AgentTD3.py:15-33]()

## Training System

The training system orchestrates the entire training process. It offers three primary execution models:

1. **Single Process Training**: Uses a single process for simpler training tasks
2. **Multi-processing Training**: Distributes work across multiple processes for scalability
3. **Multi-GPU Training**: Extends multi-processing to leverage multiple GPUs

```mermaid
flowchart TB
    subgraph "Training Entry Point"
        train_agent["train_agent()"]
        train_agent -->|Single process| train_agent_single_process["train_agent_single_process()"]
        train_agent -->|Multi-process| train_agent_multiprocessing["train_agent_multiprocessing()"]
        train_agent -->|Multi-GPU| train_agent_multiprocessing_multi_gpu["train_agent_multiprocessing_multi_gpu()"]
    end
    
    subgraph "Single Process Training"
        train_agent_single_process --> init_env["Initialize Environment"]
        init_env --> init_agent["Initialize Agent"]
        init_agent --> init_buffer["Initialize ReplayBuffer"]
        init_buffer --> train_loop["Training Loop"]
        train_loop --> explore["Agent explores Environment"]
        explore --> buffer_update["Update Buffer"]
        buffer_update --> agent_update["Update Agent Networks"]
        agent_update --> evaluate["Evaluate Performance"]
        evaluate --> save["Save Checkpoints"]
        save --> train_loop
    end
    
    subgraph "Multi-Process Training"
        train_agent_multiprocessing --> build_pipes["Build Communication Pipes"]
        build_pipes --> create_processes["Create Processes"]
        create_processes --> start_processes["Start Processes"]
        
        subgraph "Process Types"
            learner["Learner Process\nUpdates networks"]
            workers["Worker Processes\nCollect experiences"]
            evaluator["Evaluator Process\nMonitors performance"]
        end
        
        start_processes --> learner
        start_processes --> workers
        start_processes --> evaluator
        
        workers -->|"Experiences\n(state, action, reward, etc.)"| learner
        learner -->|"Updated Policy"| workers
        learner -->|"Current Policy\nTraining metrics"| evaluator
        evaluator -->|"Continue/Stop signal"| learner
    end
```

### Single Process Training Flow

In single process training, the entire training loop runs in one process:

1. Environment, agent, buffer, and evaluator are initialized
2. The agent explores the environment to collect experiences
3. These experiences are stored in the replay buffer
4. The agent updates its networks using samples from the buffer
5. The evaluator assesses agent performance and saves checkpoints
6. The loop continues until a termination condition is met

### Multi-processing Training Flow

The multi-processing approach divides work across specialized processes:

1. **Worker Processes**: Interact with environments to collect experiences
2. **Learner Process**: Updates neural networks using collected experiences
3. **Evaluator Process**: Monitors performance and handles checkpoints

Communication between processes is managed through pipes, enabling asynchronous operation.

Sources:
- [elegantrl/train/run.py:25-138]()
- [elegantrl/train/run.py:141-162]()
- [elegantrl/train/run.py:165-202]()
- [elegantrl/train/run.py:205-357]()
- [elegantrl/train/run.py:360-417]()
- [elegantrl/train/run.py:420-474]()

## Replay Buffer System

The replay buffer is a critical component for off-policy algorithms, storing transitions (state, action, reward, etc.) for learning. ElegantRL implements a sophisticated replay buffer with support for:

- Basic experience replay
- Prioritized Experience Replay (PER)
- Vectorized environment support
- History saving/loading for continued training

```mermaid
classDiagram
    class ReplayBuffer {
        +states: Tensor
        +actions: Tensor
        +rewards: Tensor
        +undones: Tensor
        +unmasks: Tensor
        +cur_size: int
        +max_size: int
        +if_use_per: bool
        +update(items)
        +sample(batch_size)
        +sample_for_per(batch_size)
        +td_error_update_for_per(is_indices, td_error)
        +save_or_load_history(cwd, if_save)
        +update_cum_rewards(get_cumulative_rewards)
    }
    
    class SumTree {
        +buf_len: int
        +max_len: int
        +tree: Tensor
        +update_id(data_id, prob)
        +update_ids(data_ids, prob)
        +get_leaf_id_and_value(v)
        +important_sampling(batch_size, beg, end, per_beta)
    }
    
    ReplayBuffer --> SumTree : uses for PER
```

The replay buffer stores transitions in a fixed-size circular buffer and provides sampling mechanisms for training. For prioritized experience replay, it uses a `SumTree` structure to efficiently sample experiences based on TD-error priority.

Sources:
- [elegantrl/train/replay_buffer.py:11-224]()
- [elegantrl/train/replay_buffer.py:226-299]()

## Evaluator System

The evaluator tracks training progress, records metrics, and handles model checkpoints. It provides:

1. Performance assessment of the current policy
2. Metric recording and visualization
3. Model checkpoint management
4. Signal generation for training termination

```mermaid
classDiagram
    class Evaluator {
        +cwd: str
        +env: Environment
        +total_step: int
        +recorder: list
        +max_r: float
        +evaluate_and_save(actor, steps, exp_r, logging_tuple)
        +save_or_load_recoder(if_save)
        +get_cumulative_rewards_and_step(actor)
        +save_training_curve_jpg()
    }
    
    class EvaluatorProc {
        +pipe0: Pipe
        +pipe1: Pipe
        +run()
    }
    
    Evaluator <|-- EvaluatorProc
```

The evaluator system integrates with the training loop, periodically evaluating the current policy and saving the best-performing models. It also generates learning curves and records important metrics.

Sources:
- [elegantrl/train/evaluator.py:12-156]()
- [elegantrl/train/evaluator.py:420-474]()

## Configuration System

The configuration system centralizes parameter management, providing defaults and validation for training hyperparameters. The `Config` class stores all parameters needed for training:

```mermaid
classDiagram
    class Config {
        +env_class: object
        +env_args: dict
        +agent_class: object
        +if_off_policy: bool
        +gamma: float
        +reward_scale: float
        +net_dims: list
        +learning_rate: float
        +batch_size: int
        +gpu_id: int
        +num_workers: int
        +cwd: str
        +break_step: int
        +init_before_training()
        +get_if_off_policy()
        +print_config()
    }
```

Key configuration categories include:

1. **Environment configuration**: Environment class, arguments, dimensionality
2. **Algorithm configuration**: Agent class, hyperparameters, policy details
3. **Training configuration**: Batch size, learning rate, buffer sizes
4. **Hardware configuration**: GPU allocation, worker counts, threading
5. **Evaluation configuration**: Checkpoint frequency, evaluation parameters

The configuration system automatically detects many parameters (like on-policy vs. off-policy) and provides sensible defaults.

Sources:
- [elegantrl/train/config.py:10-115]()

## Parallelization Architecture

ElegantRL achieves high scalability through multi-level parallelism:

```mermaid
flowchart TB
    subgraph "Parallelization Levels"
        L1["Level 1: Environment Vectorization\nParallel simulation"]
        L2["Level 2: Worker-Learner Separation\nAsynchronous experience collection/learning"]
        L3["Level 3: Multi-GPU Distribution\nScaled neural network training"]
        L4["Level 4: Population/Ensemble Training\nMultiple agent variants in parallel"]
    end
    
    subgraph "Implementation Architecture"
        direction TB
        subgraph "Multi-GPU Training"
            GPU1["GPU 1"]
            GPU2["GPU 2"]
            GPU3["GPU n"]
        end
        
        subgraph "GPU 1 Processes"
            L1_1["Learner"]
            W1_1["Worker 1"]
            W1_2["Worker 2"]
            W1_n["Worker n"]
            E1["Evaluator"]
        end
        
        subgraph "GPU 2 Processes"
            L2_1["Learner"]
            W2_1["Worker 1"]
            W2_2["Worker 2"]
            W2_n["Worker n"]
            E2["Evaluator"]
        end
        
        subgraph "GPU n Processes"
            Ln_1["Learner"]
            Wn_1["Worker 1"]
            Wn_2["Worker 2"]
            Wn_n["Worker n"]
            En["Evaluator"]
        end
        
        GPU1 --- L1_1
        L1_1 --- W1_1
        L1_1 --- W1_2
        L1_1 --- W1_n
        L1_1 --- E1
        
        GPU2 --- L2_1
        L2_1 --- W2_1
        L2_1 --- W2_2
        L2_1 --- W2_n
        L2_1 --- E2
        
        GPU3 --- Ln_1
        Ln_1 --- Wn_1
        Ln_1 --- Wn_2
        Ln_1 --- Wn_n
        Ln_1 --- En
        
        L1_1 <--> L2_1
        L1_1 <--> Ln_1
        L2_1 <--> Ln_1
    end
```

### Process Communication

The multi-processing architecture relies on pipe-based communication:

1. **Worker-Learner Communication**: Workers send collected experiences to learners; learners send updated policies to workers
2. **Learner-Evaluator Communication**: Learners send current policies and metrics to evaluators; evaluators send training signals to learners
3. **Inter-Learner Communication**: In multi-GPU setups, learners exchange data to coordinate training

This design enables asynchronous operation, minimizing process blocking and maximizing hardware utilization.

Sources:
- [elegantrl/train/run.py:141-202]()
- [elegantrl/train/run.py:205-357]()
- [elegantrl/train/run.py:165-202]()

## Cloud-Native Architecture

ElegantRL extends to cloud deployments through a microservices architecture:

```mermaid
graph TD
    subgraph "Cloud-Native Architecture"
        direction TB
        
        subgraph "Kubernetes Orchestration"
            direction TB
            Scheduler["Scheduler Service\nOrchestrates training jobs"]
            
            subgraph "Agent Pod"
                direction TB
                Worker["Worker Container\nEnvironment interaction"]
                Learner["Learner Container\nNetwork updates"]
                Evaluator["Evaluator Container\nPerformance monitoring"]
                
                Worker --> Learner
                Learner --> Evaluator
            end
            
            Scheduler --> Agent1["Agent Pod 1"]
            Scheduler --> Agent2["Agent Pod 2"]
            Scheduler --> AgentN["Agent Pod n"]
        end
        
        subgraph "Evolution Strategies"
            direction TB
            Generational["Generational Evolution\nPopulation-based training"]
            Tournament["Tournament Selection\nCompetitive agent evaluation"]
            
            Generational --> Scheduler
            Tournament --> Scheduler
        end
        
        subgraph "Cloud Resources"
            Storage["Persistent Storage\nCheckpoints & experiences"]
            ComputeNodes["Compute Nodes\nGPU/CPU resources"]
            
            Storage --> Agent1
            Storage --> Agent2
            Storage --> AgentN
            ComputeNodes --> Agent1
            ComputeNodes --> Agent2
            ComputeNodes --> AgentN
        end
    end
```

The cloud-native approach involves:

1. **Microservices**: Each component of the DRL system (worker, learner, evaluator) is implemented as a separate microservice
2. **Containerization**: Components are packaged into containers for deployment
3. **Kubernetes Orchestration**: K8s manages pod lifecycle, resource allocation, and scaling
4. **Evolution Strategies**: Population-based training with tournament selection or generational evolution

This architecture enables automatic hyperparameter tuning, fault tolerance, and elastic resource allocation.

Sources:
- [docs/source/about/cloud.rst:22-37]()

## Data Flow

The data flow through the ElegantRL system explains how state, action, and reward information moves between components:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Worker as Worker
    participant Buffer as ReplayBuffer
    participant Learner as Learner
    participant Evaluator as Evaluator
    
    Note over Worker,Evaluator: Process Initialization
    Learner->>Worker: Send initial actor (policy)
    
    loop Training Loop
        Worker->>Env: Reset/Step with action
        Env->>Worker: Return state, reward, done
        Worker->>Worker: Collect experiences
        Worker->>Learner: Send experiences
        
        Learner->>Buffer: Store experiences
        Learner->>Buffer: Sample batch
        Buffer->>Learner: Return training batch
        Learner->>Learner: Update networks
        
        Learner->>Evaluator: Send current policy
        Evaluator->>Env: Evaluate policy
        Env->>Evaluator: Return evaluation metrics
        Evaluator->>Evaluator: Record metrics, save checkpoints
        Evaluator->>Learner: Send continue/stop signal
        
        Learner->>Worker: Send updated policy
    end
```

### Off-Policy vs On-Policy

ElegantRL handles both off-policy and on-policy algorithms differently:

**Off-Policy Flow (DQN, SAC, TD3, etc.)**:
1. Experiences are stored in replay buffer
2. Random batches are sampled from buffer for learning
3. Networks are updated multiple times per data collection

**On-Policy Flow (PPO, A2C, etc.)**:
1. Experiences are processed immediately
2. Networks are updated on the latest collected batch
3. Old data is discarded after update

Sources:
- [elegantrl/train/run.py:85-138]()
- [elegantrl/train/run.py:255-320]()
- [elegantrl/agents/AgentBase.py:70-128]()
- [elegantrl/agents/AgentBase.py:171-224]()

## Summary

ElegantRL's architecture provides a flexible, scalable, and modular framework for deep reinforcement learning. Key features include:

1. **Modular Design**: Clean separation between agent algorithms, environment wrappers, training systems, and evaluation
2. **Multi-level Parallelism**: Scaling from single process to multi-GPU to cloud deployment
3. **Unified Interface**: Common `AgentBase` class for all algorithm implementations
4. **Cloud-Native Support**: Microservices, containerization, and orchestration for cloud deployment

This design allows ElegantRL to efficiently scale from simple environments on a single GPU to complex simulations across hundreds of GPUs on cloud platforms.

---

# Page: Agent Base System

# Agent Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/agents/__init__.py](elegantrl/agents/__init__.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO.py](examples/demo_A2C_PPO.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)
- [examples/demo_DDPG_TD3_SAC.py](examples/demo_DDPG_TD3_SAC.py)

</details>



The Agent Base System serves as the foundation for all reinforcement learning algorithms in ElegantRL. It defines a common interface and shared functionality that allows for consistent implementation of various reinforcement learning algorithms. This page explains the core `AgentBase` class design, how agents interact with environments, and the agent training process.

For information about specific algorithm implementations built on this foundation, see [Algorithms](#3), [Single-Agent Algorithms](#3.1), and [Multi-Agent Algorithms](#3.2).

## Core Components

The Agent Base System consists of several core components that work together to provide a flexible and extensible framework for reinforcement learning:

```mermaid
classDiagram
    class AgentBase {
        +state_dim: int
        +action_dim: int
        +if_discrete: bool
        +if_off_policy: bool
        +device: torch.device
        +act: ActorBase
        +cri: CriticBase
        +explore_env()
        +explore_action()
        +update_net()
        +update_objectives()
        +save_or_load_agent()
    }
    
    class ActorBase {
        +state_dim: int
        +action_dim: int
        +forward()
        +get_action()
    }
    
    class CriticBase {
        +state_dim: int
        +action_dim: int
        +forward()
        +get_q_values()
    }
    
    AgentBase --> ActorBase: contains
    AgentBase --> CriticBase: contains
    
    note for AgentBase "Foundation class for all RL agents"
    note for ActorBase "Base class for policy networks"
    note for CriticBase "Base class for value/Q networks"
```

The `AgentBase` class provides the interface and common implementation for all reinforcement learning agents in ElegantRL. The `ActorBase` and `CriticBase` classes define the neural network architectures for the policy and value functions, respectively.

Sources: [elegantrl/agents/AgentBase.py:16-298](). [elegantrl/agents/AgentBase.py:310-339](). [elegantrl/agents/AgentBase.py:325-341]().

## AgentBase Class Structure

The `AgentBase` class is initialized with several important parameters that define the agent's operation:

```python
def __init__(self, net_dims: [int], state_dim: int, action_dim: int, gpu_id: int = 0, args: Config = Config()):
    # Initialize parameters...
```

Key attributes include:

| Attribute | Description |
|-----------|-------------|
| `net_dims` | Dimensions of middle layers in the neural networks |
| `state_dim` | Dimension of state vectors |
| `action_dim` | Dimension of action vectors or number of discrete actions |
| `if_discrete` | Whether the action space is discrete or continuous |
| `if_off_policy` | Whether the agent uses off-policy or on-policy algorithms |
| `act` | The actor/policy network |
| `cri` | The critic/value network |
| `device` | The device (CPU/GPU) used for computation |
| `gamma` | Discount factor for future rewards |
| `batch_size` | Number of transitions sampled from the replay buffer |
| `repeat_times` | Number of times to repeat updates with the same data |
| `reward_scale` | Scale factor for rewards |
| `learning_rate` | Learning rate for neural network optimization |
| `soft_update_tau` | Target network update rate |

Sources: [elegantrl/agents/AgentBase.py:27-68]().

## Agent-Environment Interaction

The agent interacts with the environment to collect experience data through the `explore_env` method, which handles both single and vectorized environments:

```mermaid
flowchart TD
    A["explore_env()"] --> B{"if_vec_env?"}
    B -->|"Yes"| C["_explore_vec_env()"]
    B -->|"No"| D["_explore_one_env()"]
    
    C --> E["collect data for all environments in parallel"]
    D --> F["collect data for single environment"]
    
    E --> G["return collected experience"]
    F --> G
    
    G --> H["experience data:\n(states, actions, rewards, undones, unmasks)"]
```

The `explore_env` method returns a tuple of tensors containing states, actions, rewards, undone flags, and unmask flags that are used for training the agent.

For single environments, the interaction is managed by `_explore_one_env`:

```python
def _explore_one_env(self, env, horizon_len: int) -> tuple[TEN, TEN, TEN, TEN, TEN]:
    # Collect trajectories through actor-environment interaction for a single environment
    # Returns (states, actions, rewards, undones, unmasks)
```

For vectorized environments, the interaction is managed by `_explore_vec_env`:

```python
def _explore_vec_env(self, env, horizon_len: int) -> tuple[TEN, TEN, TEN, TEN, TEN]:
    # Collect trajectories through actor-environment interaction for a vectorized environment
    # Returns (states, actions, rewards, undones, unmasks)
```

Sources: [elegantrl/agents/AgentBase.py:70-170]().

## Network Update Mechanism

The agent updates its neural networks using experience data through the `update_net` method:

```mermaid
sequenceDiagram
    participant Agent as "AgentBase"
    participant Buffer as "ReplayBuffer/Tuple"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    
    Agent->>Buffer: get batch of experience
    
    loop update_times
        Agent->>Agent: update_objectives(buffer, update_t)
        Agent->>Critic: compute critic loss
        Agent->>Critic: optimizer_backward()
        Agent->>Critic: soft_update target network
        
        alt if_update_act
            Agent->>Actor: compute actor objective
            Agent->>Actor: optimizer_backward()
            Agent->>Actor: soft_update target network
        end
    end
    
    Agent->>Agent: return (obj_critic, obj_actor)
```

The `update_net` method handles the high-level training loop, while `update_objectives` defines the specific update rules for the actor and critic networks:

```python
def update_net(self, buffer: Union[ReplayBuffer, tuple]) -> tuple[float, ...]:
    # Update networks using experience data
    # Returns objective values (critic loss, actor objective)
```

```python
def update_objectives(self, buffer: ReplayBuffer, update_t: int) -> tuple[float, float]:
    # Compute and apply gradients to update networks
    # Returns objective values (critic loss, actor objective)
```

Sources: [elegantrl/agents/AgentBase.py:172-224](), [elegantrl/agents/AgentBase.py:239-268]().

## Training Process Integration

The AgentBase system integrates with the broader training process in ElegantRL through the `train_agent` function. Here's how the agent fits into the overall training workflow:

```mermaid
flowchart TB
    subgraph "Training System"
        A["Config arguments"]
        B["train_agent()"]
        C["Environment"]
        D["AgentBase"]
        E["ReplayBuffer"]
        F["Evaluator"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C <--> D
    D <--> E
    D --> F
    
    subgraph "Training Loop"
        G["agent.explore_env()"]
        H["buffer.update()"]
        I["agent.update_net()"]
        J["evaluator.evaluate_and_save()"]
    end
    
    D --> G
    G --> H
    H --> I
    I --> J
    
    style D fill:#ccc
```

The training process involves:

1. Agent initialization with configuration parameters
2. Environment setup for data collection
3. Exploration to gather experience data
4. Updating the agent's networks using the collected data
5. Evaluation to track performance

The `AgentBase` class provides the methods needed for steps 2-4, while step 5 is handled by the Evaluator.

Sources: [elegantrl/train/run.py:25-138]().

## Agent Class Hierarchy

The `AgentBase` class serves as the foundation for all reinforcement learning algorithm implementations in ElegantRL:

```mermaid
classDiagram
    AgentBase <|-- AgentDQN
    AgentBase <|-- AgentPPO
    AgentBase <|-- AgentSAC
    AgentBase <|-- AgentTD3
    AgentBase <|-- AgentDDPG
    
    AgentDQN <|-- AgentDoubleDQN
    AgentDoubleDQN <|-- AgentD3QN
    
    AgentPPO <|-- AgentA2C
    AgentPPO <|-- AgentDiscretePPO
    AgentDiscretePPO <|-- AgentDiscreteA2C
    
    AgentSAC <|-- AgentModSAC
    
    class AgentBase {
        +if_off_policy: bool
        +explore_env()
        +update_net()
    }
    
    class AgentDQN {
        +explore_action()
        +update_objectives()
    }
    
    class AgentPPO {
        +get_advantages()
        +explore_action()
    }
    
    class AgentSAC {
        +alpha_log: tensor
        +target_entropy
    }
    
    class AgentTD3 {
        +update_freq: int
        +policy_noise_std: float
    }
```

Each derived agent class implements specific algorithms by overriding key methods like `update_objectives` and `explore_action` while inheriting common functionality from the base class.

Sources: [elegantrl/agents/__init__.py:1-14](), [elegantrl/agents/AgentDQN.py:14-160](), [elegantrl/agents/AgentPPO.py:12-343](), [elegantrl/agents/AgentSAC.py:17-87](), [elegantrl/agents/AgentTD3.py:15-73]().

## Data Flow During Agent Training

The data flow during training follows a consistent pattern across all agent types, with differences in the specific update rules:

```mermaid
flowchart TD
    A["Agent initialization"]
    B["Environment interaction"]
    C["Data collection"]
    D["Buffer storage"]
    E["Network update"]
    F["Evaluation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> B
    E --> F
    
    subgraph "explore_env()"
        C1["state observation"]
        C2["action selection"]
        C3["environment step"]
        C4["reward collection"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C1
    end
    
    subgraph "update_net()"
        E1["batch sampling"]
        E2["target value computation"]
        E3["critic update"]
        E4["actor update"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    C --> C1
    E --> E1
```

This data flow is consistent across different agent types, with variations in the specific update methods and network architectures.

Sources: [elegantrl/agents/AgentBase.py:70-170](), [elegantrl/agents/AgentBase.py:172-224](), [elegantrl/train/run.py:86-138]().

## Common Utility Methods

The AgentBase system provides several utility methods used across different agent implementations:

| Method | Description |
|--------|-------------|
| `optimizer_backward` | Applies gradients to update network parameters |
| `soft_update` | Gradually updates target networks using moving average |
| `save_or_load_agent` | Serializes/deserializes agent networks to/from disk |
| `get_cumulative_rewards` | Computes cumulative rewards for collected trajectories |

These utility methods provide common functionality that is used by all agent types, promoting code reuse and consistency across implementations.

```python
def optimizer_backward(self, optimizer: th.optim, objective: TEN):
    # Apply gradients to update network parameters
```

```python
@staticmethod
def soft_update(target_net: th.nn.Module, current_net: th.nn.Module, tau: float):
    # Gradually update target network using current network
```

```python
def save_or_load_agent(self, cwd: str, if_save: bool):
    # Save or load agent networks to/from disk
```

Sources: [elegantrl/agents/AgentBase.py:239-298]().

## Neural Network Architecture 

The AgentBase system defines base classes for neural network architectures used in reinforcement learning:

```mermaid
classDiagram
    class ActorBase {
        +state_dim: int
        +action_dim: int
        +net: nn.Module
        +forward(state)
    }
    
    class CriticBase {
        +state_dim: int
        +action_dim: int
        +net: nn.Module
        +forward(state, action)
        +get_q_values(state, action)
    }
    
    class build_mlp {
        <<function>>
        +dims: [int]
        +activation: nn.Module
        +if_raw_out: bool
        +return: nn.Sequential
    }
    
    ActorBase --> build_mlp: uses
    CriticBase --> build_mlp: uses
    
    note for build_mlp "Utility to build multi-layer perceptrons"
```

The `ActorBase` class defines the interface for policy networks, while the `CriticBase` class defines the interface for value or Q-function networks. The `build_mlp` function provides a utility for constructing multi-layer perceptron networks with configurable architectures.

Sources: [elegantrl/agents/AgentBase.py:310-339](), [elegantrl/agents/AgentBase.py:325-341](), [elegantrl/agents/AgentBase.py:345-360]().

## Conclusion

The Agent Base System in ElegantRL provides a flexible and extensible foundation for implementing reinforcement learning algorithms. By defining common interfaces and functionality in the `AgentBase` class, the system enables consistent implementation of diverse algorithms while promoting code reuse and reducing duplication.

Key features of the Agent Base System include:

1. Common interface for agent-environment interaction
2. Flexible support for both single and vectorized environments
3. Standard mechanisms for network updates and training
4. Utilities for gradient computation and network updates
5. Support for saving and loading agent models

This foundation allows ElegantRL to implement a wide range of algorithms, from value-based methods like DQN to policy gradient methods like PPO, while maintaining consistency and organization in the codebase.

---

# Page: Cloud-Native Design

# Cloud-Native Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/about/cloud.rst](docs/source/about/cloud.rst)
- [docs/source/about/overview.rst](docs/source/about/overview.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/hterm.rst](docs/source/tutorial/hterm.rst)

</details>



## Purpose and Scope

This document describes ElegantRL's cloud-native architecture, which enables massively parallel reinforcement learning on cloud platforms. It covers the microservice design, containerization strategy, Kubernetes orchestration, and evolution mechanisms that form the foundation of ElegantRL's scalable and elastic computing approach. For information about the parallel training implementation details, see [Parallel Training](#4.3).

## Cloud-Native Approach

ElegantRL is designed as a cloud-native framework that supports distributed training across potentially thousands of GPUs. The cloud-native approach follows three key principles:

1. **Microservices**: Breaking down the reinforcement learning system into specialized components
2. **Containerization**: Packaging components for portable and consistent deployment
3. **Orchestration**: Automating deployment, scaling, and management of containerized applications

This design enables ElegantRL to efficiently utilize cloud resources while providing fault isolation, scalability, and elasticity.

Sources: [docs/source/about/cloud.rst:22-37](), [docs/source/about/overview.rst:11-14]()

## Architecture Overview

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph "Cloud Infrastructure"
        direction TB
        K8s["Kubernetes Orchestrator"]
        GPU["GPU Resources"]
        Storage["Cloud Storage"]
    end

    subgraph "Agent Population"
        direction TB
        
        subgraph "Agent Pod 1"
            Worker1["Worker\n(Environment Interaction)"]
            Learner1["Learner\n(Policy Updates)"]
            Evaluator1["Evaluator\n(Performance Monitoring)"]
            
            Worker1 --> |"Experiences"| Learner1
            Learner1 --> |"Updated Policy"| Worker1
            Learner1 --> |"Checkpoints"| Evaluator1
            Evaluator1 --> |"Metrics"| Learner1
        end
        
        subgraph "Agent Pod 2"
            Worker2["Worker\n(Environment Interaction)"]
            Learner2["Learner\n(Policy Updates)"]
            Evaluator2["Evaluator\n(Performance Monitoring)"]
            
            Worker2 --> |"Experiences"| Learner2
            Learner2 --> |"Updated Policy"| Worker2
            Learner2 --> |"Checkpoints"| Evaluator2
            Evaluator2 --> |"Metrics"| Learner2
        end
        
        subgraph "Agent Pod N"
            WorkerN["Worker\n(Environment Interaction)"]
            LearnerN["Learner\n(Policy Updates)"]
            EvaluatorN["Evaluator\n(Performance Monitoring)"]
            
            WorkerN --> |"Experiences"| LearnerN
            LearnerN --> |"Updated Policy"| WorkerN
            LearnerN --> |"Checkpoints"| EvaluatorN
            EvaluatorN --> |"Metrics"| LearnerN
        end
    end
    
    subgraph "Orchestration Layer"
        direction TB
        EvoScheduler["Evolution Scheduler"]
        Leaderboard["Performance Leaderboard"]
        
        EvoScheduler --> |"Creates/Manages"| K8s
        Leaderboard --> |"Informs"| EvoScheduler
    end
    
    K8s --> |"Provisions"| "Agent Pod 1"
    K8s --> |"Provisions"| "Agent Pod 2"
    K8s --> |"Provisions"| "Agent Pod N"
    
    "Agent Pod 1" --> |"Performance\nMetrics"| Leaderboard
    "Agent Pod 2" --> |"Performance\nMetrics"| Leaderboard
    "Agent Pod N" --> |"Performance\nMetrics"| Leaderboard
    
    GPU --> |"Allocated to"| "Agent Pod 1"
    GPU --> |"Allocated to"| "Agent Pod 2"
    GPU --> |"Allocated to"| "Agent Pod N"
    
    Storage --> |"Persistent\nStorage"| "Agent Pod 1"
    Storage --> |"Persistent\nStorage"| "Agent Pod 2"
    Storage --> |"Persistent\nStorage"| "Agent Pod N"
```

Sources: [docs/source/about/cloud.rst:22-37](), [docs/source/about/overview.rst:11-14]()

## Microservice Architecture

ElegantRL organizes each reinforcement learning agent as a collection of specialized microservices, each with distinct responsibilities and clear interfaces for communication. This modular approach enables efficient parallel execution and simplified component customization.

### Core Microservices

1. **Worker**: Handles environment interaction, collecting experiences by executing the current policy
2. **Learner**: Performs neural network updates using experiences collected by workers
3. **Evaluator**: Monitors agent performance, saves checkpoints, and reports metrics
4. **Orchestrator**: Coordinates the creation, scheduling, and termination of agent pods

### Microservice Interaction Diagram

```mermaid
sequenceDiagram
    participant Orchestrator
    participant Worker
    participant Learner
    participant Evaluator
    participant Storage
    
    Note over Orchestrator: Initiates agent pod

    Orchestrator->>Worker: Create & configure
    Orchestrator->>Learner: Create & configure 
    Orchestrator->>Evaluator: Create & configure
    
    loop Training Process
        Worker->>Worker: Generate experiences 
        Worker->>Learner: Send experiences
        Learner->>Learner: Update policy
        Learner->>Worker: Send updated policy
        
        opt Periodic Evaluation
            Learner->>Evaluator: Send model checkpoint
            Evaluator->>Evaluator: Evaluate performance
            Evaluator->>Storage: Save checkpoint
            Evaluator->>Orchestrator: Report metrics
        end
    end
    
    opt Evolution Event
        Orchestrator->>Orchestrator: Compare agent metrics
        Orchestrator->>Orchestrator: Apply evolution strategy
        Orchestrator->>Worker: Update configuration
        Orchestrator->>Learner: Update configuration
        Orchestrator->>Evaluator: Update configuration
    end
```

Sources: [docs/source/about/cloud.rst:27-28]()

## Containerization Strategy

ElegantRL employs containerization to package each microservice, providing a lightweight, portable, and consistent execution environment regardless of the underlying infrastructure.

### Container Organization

- Each agent is encapsulated in a Kubernetes **pod**
- Within each pod, microservices (worker, learner, evaluator) run in separate **containers**
- Containers communicate through well-defined APIs
- Container images package all dependencies needed for execution

### Benefits of Containerization

1. **Isolation**: Each microservice operates in its isolated environment
2. **Portability**: Consistent execution across different cloud providers
3. **Resource Control**: Fine-grained control over CPU, memory, and GPU allocation
4. **Fault Tolerance**: Failures in one container don't affect others
5. **Security**: Improved isolation between components

Sources: [docs/source/about/cloud.rst:29-31]()

## Kubernetes Orchestration

ElegantRL leverages Kubernetes (K8s) to automate the deployment, scaling, and management of containerized agents. The orchestration layer handles resource allocation, scaling decisions, and evolution strategies.

### Orchestration Responsibilities

1. **Pod Lifecycle Management**: Creating, monitoring, and terminating agent pods
2. **Resource Allocation**: Distributing GPU, CPU, and memory resources
3. **Scaling**: Dynamically adjusting resources based on workload
4. **Evolution Coordination**: Implementing agent population management strategies
5. **Fault Recovery**: Handling failures and restarting components as needed

Sources: [docs/source/about/cloud.rst:31-32]()

## Evolution Strategies

ElegantRL supports two evolution strategies for managing agent populations and improving performance over time:

### Generational Evolution

```mermaid
graph TD
    subgraph "Generation 1"
        A1["Agent 1.1"]
        A2["Agent 1.2"]
        A3["Agent 1.3"]
        A4["Agent 1.4"]
    end
    
    subgraph "Selection & Mutation"
        Select["Select Top Performers"]
        Mutate["Create Mutations"]
    end
    
    subgraph "Generation 2"
        B1["Agent 2.1"]
        B2["Agent 2.2"]
        B3["Agent 2.3"]
        B4["Agent 2.4"]
    end
    
    A1 --> Select
    A2 --> Select
    A3 --> Select
    A4 --> Select
    
    Select --> Mutate
    Mutate --> B1
    Mutate --> B2
    Mutate --> B3
    Mutate --> B4
```

In generational evolution:
- A population of agents with different hyperparameters trains simultaneously
- At the end of a generation, performance metrics are evaluated
- Top-performing agents are selected for reproduction
- New agents are created with mutations of the successful hyperparameters
- The process repeats for multiple generations

### Tournament-Based Evolution

```mermaid
graph TD
    subgraph "Active Population"
        A1["Agent 1"]
        A2["Agent 2"]
        A3["Agent 3"]
        A4["Agent 4"]
        A5["Agent 5"]
    end
    
    Leaderboard["Performance Leaderboard"]
    
    subgraph "Tournament"
        Tournament["Regular Performance Evaluation"]
    end
    
    subgraph "Evolution"
        Replace["Replace Worst Performers"]
        New["Add New Agents"]
    end
    
    A1 --> Tournament
    A2 --> Tournament
    A3 --> Tournament
    A4 --> Tournament
    A5 --> Tournament
    
    Tournament --> Leaderboard
    Leaderboard --> Replace
    Replace --> New
    New --> A1
    New --> A5
```

In tournament-based evolution:
- A fixed-size population of agents trains continuously
- Agents are regularly evaluated in "tournaments"
- Performance metrics are recorded on a leaderboard
- Periodically, the worst-performing agents are replaced
- New agents are created based on mutations of top performers
- The population constantly evolves without discrete generations

Sources: [docs/source/about/cloud.rst:33-37]()

## Resource Management and Elasticity

One of ElegantRL's key strengths is its elastic resource allocation, which adapts to available cloud resources and workload requirements.

### GPU Resource Allocation

```mermaid
graph TD
    subgraph "GPU Resource Pool"
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU4["GPU 4"]
        GPUN["GPU N"]
    end
    
    subgraph "Agent Resource Requirements"
        A1["Agent 1: High Compute"]
        A2["Agent 2: Medium Compute"]
        A3["Agent 3: Low Compute"]
    end
    
    subgraph "Dynamic Allocation"
        Scheduler["K8s Scheduler"]
    end
    
    A1 --> |"Resource Request"| Scheduler
    A2 --> |"Resource Request"| Scheduler
    A3 --> |"Resource Request"| Scheduler
    
    Scheduler --> |"Allocate"| GPU1
    Scheduler --> |"Allocate"| GPU2
    Scheduler --> |"Allocate"| GPU3
    Scheduler --> |"Allocate"| GPU4
    Scheduler --> |"Allocate"| GPUN
    
    Monitoring["Resource Monitoring"]
    
    GPU1 --> Monitoring
    GPU2 --> Monitoring
    GPU3 --> Monitoring
    GPU4 --> Monitoring
    GPUN --> Monitoring
    
    Monitoring --> |"Usage Metrics"| Scheduler
```

### Elasticity Features

1. **Flexible Resource Allocation**: Resources can be allocated according to the number of workers, learners, and agents
2. **Dynamic Scaling**: Automatically adjusts to meet changing resource availability on the cloud
3. **Priority-Based Scheduling**: Critical components receive resources preferentially
4. **Resource Limits**: Prevents any single component from monopolizing resources
5. **Monitoring and Adjustment**: Continuous monitoring enables resource reallocation as needed

Sources: [docs/source/about/overview.rst:19-23]()

## Trading Computing Power for Stability

A key aspect of ElegantRL's cloud-native design is the ability to leverage massive computing power to enhance the stability of reinforcement learning algorithms. The cloud-native architecture enables two stability-enhancing approaches:

1. **Ensemble Methods**: Running multiple instances of the same algorithm with different seeds/hyperparameters
2. **Hamiltonian-term (H-term) Enhancement**: A compute-intensive regularization technique that trades computing power for stability

The H-term enhancement requires significant computational resources for trajectory optimization but can substantially improve algorithm stability. ElegantRL's cloud-native design allows efficient parallelization of these computations across GPU resources.

Sources: [docs/source/tutorial/hterm.rst:5-38](), [docs/source/about/overview.rst:22-23]()

## Conclusion

ElegantRL's cloud-native design combines microservices, containerization, and Kubernetes orchestration to create a highly scalable and elastic reinforcement learning framework. This architecture efficiently utilizes cloud resources to enable massively parallel training across hundreds or thousands of GPUs, improving both performance and stability of reinforcement learning algorithms.

The design facilitates both research and production use cases by abstracting away the complexities of distributed computing, allowing users to focus on defining environments and agent configurations rather than managing infrastructure.

Sources: [docs/source/about/cloud.rst:8-21](), [docs/source/about/overview.rst:17-26]()

---

# Page: Evaluator System

# Evaluator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/evaluator.rst](docs/source/api/evaluator.rst)
- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)

</details>



The Evaluator System is a core component of ElegantRL responsible for monitoring agent performance, saving model checkpoints, generating learning curves, and supporting tournament-based training. It operates as a standalone system that can run independently from the training process, allowing for asynchronous evaluation of agent performance to guide training, especially in distributed scenarios.

This document covers the architecture, process flow, and integration points of the Evaluator System. For information about the overall training process, see [Training System](#4).

## System Architecture

The Evaluator System consists of two main components:
1. The `Evaluator` class - Core evaluation logic for assessing agent performance
2. The `EvaluatorProc` class - A process-based wrapper for parallel training scenarios

The evaluation system maintains performance metrics, handles model saving, and determines when to terminate training. It can be used in both single-process and multi-process training modes.

```mermaid
classDiagram
    class Evaluator {
        -cwd: str
        -env: Environment
        -total_step: int
        -start_time: float
        -eval_times: int
        -eval_per_step: int
        -max_r: float
        -recorder: list
        -get_cumulative_rewards_and_step()
        -evaluate_and_save()
        -save_training_curve_jpg()
    }
    
    class EvaluatorProc {
        -pipe0: Pipe
        -pipe1: Pipe
        -args: Config
        +run()
    }
    
    EvaluatorProc --> Evaluator : instantiates
```

Sources: [elegantrl/train/evaluator.py:12-55](elegantrl/train/evaluator.py:12-55), [elegantrl/train/run.py:420-474](elegantrl/train/run.py:420-474)

### Key Components and Responsibilities

The Evaluator System has several key responsibilities:

| Component | Responsibility |
|-----------|----------------|
| Performance Assessment | Evaluates agents by running them in evaluation environments |
| Model Persistence | Saves model checkpoints based on performance milestones |
| Metrics Collection | Gathers and records performance metrics like episode returns and steps |
| Learning Visualization | Generates learning curves to visualize training progress |
| Training Termination | Determines when to stop training based on performance or steps |
| Tournament Support | Enables tournament-based ensemble training via a leaderboard |

Sources: [elegantrl/train/evaluator.py:12-55](elegantrl/train/evaluator.py:12-55), [docs/source/api/evaluator.rst:4-18](docs/source/api/evaluator.rst:4-18)

## Evaluation Process Flow

The evaluation process assesses agent performance by running the agent's policy (actor) in an evaluation environment and collecting performance metrics.

```mermaid
flowchart TD
    A["evaluate_and_save(actor, steps, exp_r, logging_tuple)"] --> B["Check if evaluation needed"]
    B -->|"Yes"| C["Run agent in evaluation environment"]
    B -->|"No"| END
    
    C --> D["Calculate metrics\n(mean/std rewards, steps)"]
    D --> E["Record metrics and update TensorBoard"]
    E --> F["Compare with previous best performance"]
    
    F -->|"Better"| G["Save actor model\nIf requested"]
    F -->|"Not better"| H["Check periodic save"]
    
    G --> I["Save learning curve"]
    H -->|"Save period reached"| J["Save actor model"]
    H -->|"Not reached"| END
    
    J --> I
    I --> END["End evaluation"]
```

Sources: [elegantrl/train/evaluator.py:56-125](elegantrl/train/evaluator.py:56-125)

The evaluation process involves these key steps:

1. **Decision Point**: Evaluation is triggered based on total training steps or time intervals
2. **Environment Interaction**: The agent's policy interacts with a separate evaluation environment
3. **Metric Collection**: Performance metrics like average rewards and steps are collected
4. **Record Keeping**: Metrics are recorded for tracking and visualization
5. **Model Management**: Policies are saved when performance improves or periodically
6. **Visualization**: Learning curves are updated to visualize progress

Sources: [elegantrl/train/evaluator.py:56-125](elegantrl/train/evaluator.py:56-125), [elegantrl/train/evaluator.py:135-145](elegantrl/train/evaluator.py:135-145)

## Integration with Training Loop

The Evaluator system is integrated into the training loop in ElegantRL and works differently depending on whether single-process or multi-process training is used.

### Single-Process Integration

In single-process training, the Evaluator directly interacts with the training loop:

```mermaid
sequenceDiagram
    participant TP as TrainingProcess
    participant Agent
    participant Env as Environment
    participant Eval as Evaluator
    
    TP->>Agent: initialize
    TP->>Env: initialize
    TP->>Eval: initialize
    
    loop Training Loop
        Agent->>Env: explore_env(horizon_len)
        Env-->>Agent: buffer_items
        Agent->>Agent: update_net(buffer)
        Agent-->>TP: logging_tuple
        
        TP->>Eval: evaluate_and_save(actor, steps, exp_r, logging_tuple)
        Eval->>Env: get_cumulative_rewards_and_step(actor)
        Env-->>Eval: rewards_steps_ten
        
        Eval-->>TP: if_train (continue or stop)
    end
```

Sources: [elegantrl/train/run.py:39-138](elegantrl/train/run.py:39-138)

### Multi-Process Integration

In multi-process training, the Evaluator runs as a separate process and communicates with the Learner process via pipes:

```mermaid
flowchart LR
    subgraph "Processes"
        L["Learner Process"] <-->|"actor, steps, exp_r, logging_tuple"| E["Evaluator Process"]
        L <-->|"actors, buffer_items"| W["Worker Processes"]
    end
    
    subgraph "Evaluator Components"
        E --> Eval["Evaluator"]
        Eval --> EvalEnv["Evaluation Environment"]
    end
    
    E -->|"if_train (continue or stop)"| L
```

Sources: [elegantrl/train/run.py:141-209](elegantrl/train/run.py:141-209), [elegantrl/train/run.py:420-474](elegantrl/train/run.py:420-474)

## Evaluator Process in Parallel Training

The `EvaluatorProc` class encapsulates the Evaluator functionality in a separate process for multi-process training scenarios. It handles communication with the Learner process and manages the evaluation loop.

```mermaid
sequenceDiagram
    participant LP as LearnerProcess
    participant EP as EvaluatorProc
    participant Eval as Evaluator
    participant EE as EvalEnvironment
    
    EP->>Eval: initialize
    EP->>EE: initialize

    loop Evaluation Loop
        LP->>EP: send(actor, steps, exp_r, logging_tuple)
        EP->>Eval: evaluate_and_save(actor, steps, exp_r, logging_tuple)
        Eval->>EE: get_cumulative_rewards_and_step(actor)
        EE-->>Eval: rewards_steps_ten
        
        Eval-->>EP: metrics and if_train
        EP->>LP: send(if_train)
    end
    
    opt Training Complete
        EP->>Eval: save_training_curve_jpg()
        EP->>EE: close()
    end
```

Sources: [elegantrl/train/run.py:420-474](elegantrl/train/run.py:420-474)

The key steps in the parallel evaluation process are:
1. **Initialization**: Set up Evaluator and evaluation environment
2. **Communication**: Receive models and metrics from Learner process
3. **Evaluation**: Assess agent performance in evaluation environment
4. **Decision Making**: Determine whether to continue training
5. **Response**: Send training signals back to Learner process
6. **Termination**: Save final metrics and close resources when complete

Sources: [elegantrl/train/run.py:420-474](elegantrl/train/run.py:420-474)

## Performance Metrics and Visualization

The Evaluator collects and visualizes key performance metrics to track training progress:

### Collected Metrics

| Metric | Description |
|--------|-------------|
| Total Steps | Number of environment steps taken during training |
| Training Time | Time elapsed since start of training |
| Average Reward | Mean cumulative reward across evaluation episodes |
| Reward Standard Deviation | Variability in cumulative rewards |
| Average Steps | Mean number of steps per evaluation episode |
| Steps Standard Deviation | Variability in episode lengths |
| Exploration Reward | Average reward during exploration (not evaluation) |
| Critic Loss | Loss value of the critic network |
| Actor Objective | Objective value of the actor network |

Sources: [elegantrl/train/evaluator.py:32-43](elegantrl/train/evaluator.py:32-43), [elegantrl/train/evaluator.py:75-93](elegantrl/train/evaluator.py:75-93)

### Learning Curve Visualization

The Evaluator generates learning curves to visualize training progress, showing:
- Episode return statistics (mean and standard deviation)
- Exploration rewards
- Actor and critic objectives

```mermaid
graph TD
    subgraph "Learning Curve Generation"
        A["recorder data\n(steps, returns, losses)"] --> B["draw_learning_curve()"]
        B --> C["plot subplots\n(return, objectives)"]
        C --> D["save as jpg in cwd"]
    end
```

Sources: [elegantrl/train/evaluator.py:147-156](elegantrl/train/evaluator.py:147-156), [elegantrl/train/evaluator.py:241-302](elegantrl/train/evaluator.py:241-302)

## Integration with Tournament-Based Training

The Evaluator System supports tournament-based ensemble training by providing performance metrics that can be used to rank agents in a leaderboard system.

```mermaid
flowchart TD
    A["Agent Population"] --> B["Evaluation Phase"]
    B --> C["Performance Metrics"]
    C --> D["Leaderboard Ranking"]
    D --> E["Tournament Selection"]
    E --> F["New Agent Population"]
    F --> B
```

This tournament-based approach enables:
1. **Population-Based Training**: Maintaining and evolving a population of agents
2. **Competitive Selection**: Selecting best-performing agents for continued training
3. **Policy Evolution**: Combining successful policies to explore the solution space
4. **Stability**: Mitigating performance collapse through diversity

Sources: [docs/source/api/evaluator.rst:10-11](docs/source/api/evaluator.rst:10-11)

## Checkpointing and Model Saving

The Evaluator implements a policy for saving agent models based on performance:

1. **Best Performance**: Save when average reward exceeds previous maximum
2. **Periodic Saving**: Save at regular intervals based on `save_gap`
3. **Overwrite Option**: Optionally overwrite previous best or keep all checkpoints
4. **Learning Curve**: Save an updated learning curve with each model

```mermaid
flowchart TD
    A["evaluate_and_save()"] --> B{"average reward > previous max?"}
    B -->|"Yes"| C["if_over_write = True?"]
    B -->|"No"| D["save_counter == save_gap?"]
    
    C -->|"Yes"| E["Save as 'actor.pt'"]
    C -->|"No"| F["Save as 'actor__timestamp_reward.pt'"]
    
    D -->|"Yes"| G["Reset save_counter\nif_over_write = True?"]
    D -->|"No"| H["No save"]
    
    G -->|"Yes"| I["Save as 'actor.pt'"]
    G -->|"No"| J["Save as 'actor__timestamp.pt'"]
    
    E --> K["Save training curve"]
    F --> K
    I --> K
    J --> K
```

Sources: [elegantrl/train/evaluator.py:102-125](elegantrl/train/evaluator.py:102-125)

## Summary

The Evaluator System in ElegantRL serves as:

1. A **performance monitor** that tracks agent progress during training
2. A **checkpoint manager** that saves models based on performance criteria
3. A **visualization tool** that generates learning curves
4. A **tournament enabler** that supports population-based training
5. A **termination decider** that determines when to stop training

The system can operate in both single-process and multi-process training modes, making it flexible for different training scenarios and computational environments.

Sources: [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py), [elegantrl/train/run.py:420-474](elegantrl/train/run.py:420-474)

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)
- [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst)
- [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)
- [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst)
- [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst)
- [docs/source/algorithms/mappo.rst](docs/source/algorithms/mappo.rst)
- [docs/source/algorithms/matd3.rst](docs/source/algorithms/matd3.rst)
- [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)
- [docs/source/algorithms/qmix.rst](docs/source/algorithms/qmix.rst)
- [docs/source/algorithms/redq.rst](docs/source/algorithms/redq.rst)
- [docs/source/algorithms/rode.rst](docs/source/algorithms/rode.rst)
- [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst)
- [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst)
- [docs/source/algorithms/vdn.rst](docs/source/algorithms/vdn.rst)
- [docs/source/api/config.rst](docs/source/api/config.rst)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning algorithms implemented in ElegantRL. It covers both single-agent and multi-agent algorithms, their architectural relationships, and key extensions. For details on the training system that executes these algorithms, see [Training System](#4).

## Algorithm Categories

ElegantRL implements four main categories of reinforcement learning algorithms:

```mermaid
graph TD
    Algorithms["ElegantRL Algorithms"] --> ValueBased["Value-Based Algorithms"]
    Algorithms --> PolicyGradient["Policy Gradient Algorithms"]
    Algorithms --> ActorCritic["Actor-Critic Algorithms"]
    Algorithms --> MultiAgent["Multi-Agent Algorithms"]
    
    ValueBased --> DQN["DQN"]
    ValueBased --> DoubleDQN["Double DQN"]
    ValueBased --> D3QN["D3QN (Dueling DQN)"]
    
    PolicyGradient --> PPO["PPO"]
    PolicyGradient --> A2C["A2C"]
    
    ActorCritic --> DDPG["DDPG"]
    ActorCritic --> TD3["TD3"]
    ActorCritic --> SAC["SAC"]
    ActorCritic --> ModSAC["Modified SAC"]
    ActorCritic --> REDQ["REDQ"]
    
    MultiAgent --> MADDPG["MADDPG"]
    MultiAgent --> MAPPO["MAPPO"]
    MultiAgent --> MATD3["MATD3"]
    MultiAgent --> QMix["QMix"]
    MultiAgent --> VDN["VDN"]
    
    subgraph "H-term Extensions"
        SAC_H["SAC+H"]
        PPO_H["PPO+H"]
        DDPG_H["DDPG+H"]
    end
    
    SAC --> SAC_H
    PPO --> PPO_H
    DDPG --> DDPG_H
```

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/double_dqn.rst), [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst), [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst), [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst)

### Value-Based Algorithms

Value-based algorithms learn a value function that estimates the expected return for state-action pairs, primarily used for environments with discrete action spaces:

- **DQN (Deep Q-Network)**: Approximates Q-values using neural networks with experience replay and target networks for stability
- **Double DQN**: Addresses DQN's overestimation bias by decoupling action selection and evaluation
- **D3QN (Dueling Double DQN)**: Extends Double DQN with a dueling architecture that separates state value and action advantage calculation

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst), [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)

### Policy Gradient Algorithms

Policy gradient algorithms learn a policy directly by optimizing policy parameters through gradient ascent:

- **PPO (Proximal Policy Optimization)**: Uses a surrogate objective with clipped probability ratios to ensure stable updates
- **A2C (Advantage Actor-Critic)**: A synchronous version of A3C that combines policy gradients with value function estimation

Sources: [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst), [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)

### Actor-Critic Algorithms

Actor-critic algorithms combine value-based and policy gradient methods, using a critic to estimate values and an actor to optimize the policy:

- **DDPG (Deep Deterministic Policy Gradient)**: For continuous action spaces, using deterministic policies and off-policy learning
- **TD3 (Twin Delayed DDPG)**: Improves DDPG with twin critics, delayed policy updates, and target policy smoothing
- **SAC (Soft Actor-Critic)**: Maximizes both expected return and entropy for improved exploration
- **Modified SAC**: Dynamic adjustment of policy update frequency based on critic loss
- **REDQ (Randomized Ensembled Double Q-Learning)**: Uses ensemble critics and in-target minimization for improved sample efficiency

Sources: [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst), [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst), [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst), [docs/source/algorithms/redq.rst](docs/source/algorithms/redq.rst)

### Multi-Agent Algorithms

Multi-agent algorithms handle environments with multiple interacting agents:

- **MADDPG (Multi-Agent DDPG)**: Extends DDPG with centralized training and decentralized execution
- **MAPPO (Multi-Agent PPO)**: Adapts PPO for multi-agent settings with shared network parameters
- **MATD3 (Multi-Agent TD3)**: Applies TD3 improvements to multi-agent environments
- **QMix**: Value-based method with monotonic value function factorization
- **VDN (Value Decomposition Networks)**: Decomposes team value function into individual agent value functions

Sources: [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst), [docs/source/algorithms/mappo.rst](docs/source/algorithms/mappo.rst), [docs/source/algorithms/matd3.rst](docs/source/algorithms/matd3.rst), [docs/source/algorithms/qmix.rst](docs/source/algorithms/qmix.rst), [docs/source/algorithms/vdn.rst](docs/source/algorithms/vdn.rst)

## Agent Class Hierarchy

All algorithms in ElegantRL are implemented through a hierarchy of agent classes:

```mermaid
graph TD
    AgentBase["AgentBase"] --> AgentDQN["AgentDQN"]
    AgentBase --> AgentPPO["AgentPPO"]
    AgentBase --> AgentSAC["AgentSAC"]
    AgentBase --> AgentTD3["AgentTD3"]
    AgentBase --> AgentDDPG["AgentDDPG"]
    AgentBase --> AgentA2C["AgentA2C"]
    
    AgentDQN --> AgentDoubleDQN["AgentDoubleDQN"]
    AgentDoubleDQN --> AgentD3QN["AgentD3QN"]
    
    AgentSAC --> AgentModSAC["AgentModSAC"]
    AgentSAC --> AgentREDQ["AgentREDQ"]
    
    AgentBase --> MARLBase["Multi-Agent Base"]
    MARLBase --> AgentMADDPG["AgentMADDPG"]
    MARLBase --> AgentMAPPO["AgentMAPPO"]
    MARLBase --> AgentMATD3["AgentMATD3"]
    MARLBase --> AgentQMix["AgentQMix"]
    MARLBase --> AgentVDN["AgentVDN"]
```

The `AgentBase` class provides common functionality like initialization, action selection, and model saving/loading, which is inherited by all algorithm-specific agent classes.

Sources: All algorithm documentation files

## Common Features and Extensions

ElegantRL algorithms support various enhancements to improve performance:

| Feature | Description | Supported Algorithms |
|---------|-------------|---------------------|
| Experience Replay | Stores and reuses past experiences | DQN, Double DQN, DDPG, TD3, SAC, REDQ, MADDPG, QMix |
| Target Networks | Slowly updated networks for stable learning | All algorithms |
| Gradient Clipping | Prevents large parameter updates | All algorithms |
| Prioritized Experience Replay | Prioritizes samples based on TD error | DQN, Double DQN, DDPG, TD3, SAC |
| Dueling Architecture | Separates state value and action advantage | DQN, Double DQN |
| Generalized Advantage Estimation | Balances bias and variance in advantage estimation | PPO, A2C |
| H-term Stability Enhancement | Hamiltonian-term regularization for improved stability | SAC+H, PPO+H, DDPG+H |

Sources: [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst), [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst), [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)

## Algorithm Integration with Training System

The algorithms are designed to work seamlessly with ElegantRL's training system:

```mermaid
flowchart LR
    Config["Arguments Class"] --> |"configures"| Training["train_agent Function"]
    
    subgraph "Training Loop"
        Training --> |"initializes"| Agent["Agent (Algorithm Implementation)"]
        Training --> |"initializes"| Environment["Environment"]
        Training --> |"initializes"| ReplayBuffer["Replay Buffer"]
        Training --> |"initializes"| Evaluator["Evaluator"]
        
        Agent --> |"selects actions"| Environment
        Environment --> |"provides states/rewards"| Agent
        Agent --> |"stores experiences"| ReplayBuffer
        ReplayBuffer --> |"provides samples"| Agent
        Agent --> |"updates networks"| Agent
        Evaluator --> |"evaluates performance"| Agent
    end
```

Each algorithm provides implementations for the following key methods:
- `select_action`: For choosing actions in the environment
- `update_net`: For updating the policy/value networks from experience
- `save_load_model`: For checkpoint management

Sources: [docs/source/api/config.rst](docs/source/api/config.rst)

## Algorithm Implementations

### Value-Based Algorithms Example: DQN

DQN uses a neural network to approximate Q-values with the following extensions:
- Experience replay
- Target network (soft update)
- Gradient clipping
- Optional dueling architecture
- Optional prioritized experience replay

Key code example:

```python
args = Arguments(env=build_env('CartPole-v0'), agent=AgentDQN())
args.cwd = 'demo_CartPole_DQN'
args.target_return = 195
args.agent.if_use_dueling = True  # Enable dueling network architecture
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/dqn.rst:24-40](docs/source/algorithms/dqn.rst)

### Actor-Critic Example: SAC

SAC maximizes both expected return and entropy with these features:
- Experience replay
- Target network
- Twin critics to reduce overestimation
- Learnable entropy coefficient
- Optional prioritized experience replay

Key code example:

```python
args = Arguments(env=build_env('Pendulum-v0'), agent=AgentSAC())
args.cwd = 'demo_Pendulum_SAC'
args.env.target_return = -200
args.reward_scale = 2 ** -2  # Reward scaling instead of clipping
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/sac.rst:24-37](docs/source/algorithms/sac.rst)

### On-Policy Example: PPO

PPO uses a surrogate objective with these features:
- Clipped probability ratio for stable updates
- Generalized Advantage Estimation
- Multiple epochs of optimization per data collection
- Support for both continuous and discrete action spaces

Key code example:

```python
args = Arguments(env=build_env('BipedalWalker-v3'), agent=AgentPPO())
args.cwd = 'demo_BipedalWalker_PPO'
args.env.target_return = 300
args.reward_scale = 2 ** -2
train_and_evaluate(args)
```

Sources: [docs/source/algorithms/ppo.rst:24-37](docs/source/algorithms/ppo.rst)

### Multi-Agent Example: MADDPG

MADDPG extends DDPG to multi-agent settings with:
- Centralized training with decentralized execution
- Multiple agents with individual critics that observe global state
- Shared replay buffer for all agents

Key code snippet:

```python
def update_net(self, buffer, batch_size, repeat_times, soft_update_tau):
    buffer.update_now_len()
    self.batch_size = batch_size
    self.update_tau = soft_update_tau
    rewards, dones, actions, observations, next_obs = buffer.sample_batch(self.batch_size)
    for index in range(self.n_agents):
        self.update_agent(rewards, dones, actions, observations, next_obs, index)

    for agent in self.agents:
        self.soft_update(agent.cri_target, agent.cri, self.update_tau)
        self.soft_update(agent.act_target, agent.act, self.update_tau)
```

Sources: [docs/source/algorithms/maddpg.rst:17-29](docs/source/algorithms/maddpg.rst)

## H-term Stability Enhancement

The H-term (Hamiltonian-term) enhancement adds a regularization term to improve training stability. It's available for:
- SAC+H
- PPO+H
- DDPG+H

This extension is particularly useful for environments with complex dynamics or where standard algorithms exhibit instability.

Sources: Algorithm documentation files

## Algorithm Selection Guidelines

When choosing an algorithm for your specific task, consider:

1. **Action Space**:
   - Discrete: DQN, Double DQN, D3QN, Discrete PPO, Discrete A2C
   - Continuous: DDPG, TD3, SAC, PPO, A2C

2. **Sample Efficiency**:
   - Off-policy algorithms (DQN, DDPG, TD3, SAC, REDQ) are generally more sample-efficient
   - REDQ is specifically designed for high sample efficiency with UTD ratio >> 1

3. **Stability**:
   - TD3 and SAC tend to be more stable than DDPG
   - PPO is generally more stable than A2C
   - H-term variants provide additional stability in complex environments

4. **Multi-Agent Settings**:
   - Cooperative tasks: MAPPO, QMix, VDN
   - Mixed cooperative-competitive tasks: MADDPG, MATD3

Sources: All algorithm documentation files

---

# Page: Single-Agent Algorithms

# Single-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)
- [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst)
- [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)
- [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst)
- [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)
- [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst)
- [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst)
- [docs/source/api/config.rst](docs/source/api/config.rst)

</details>



This page documents the single-agent reinforcement learning algorithms implemented in ElegantRL. For multi-agent algorithms, see [Multi-Agent Algorithms](#3.2).

## Overview

ElegantRL provides a comprehensive suite of state-of-the-art single-agent reinforcement learning algorithms that can be applied to a wide range of environments. These algorithms are categorized into three main groups:

1. **Value-based algorithms**: Learn a value function that estimates expected returns, then derive a policy from it
2. **Policy gradient algorithms**: Directly optimize policy parameters without necessarily learning a value function
3. **Actor-critic algorithms**: Hybrid approaches that combine policy optimization with value function estimation

The following diagram illustrates the hierarchy and relationships between the implemented single-agent algorithms:

```mermaid
graph TD
    subgraph "Value-Based Algorithms"
        DQN["AgentDQN\n(Deep Q-Network)"]
        DoubleDQN["AgentDoubleDQN\n(Double DQN)"]
        D3QN["AgentD3QN\n(Dueling Double DQN)"]
        
        DQN --> DoubleDQN
        DoubleDQN --> D3QN
    end
    
    subgraph "Actor-Critic Algorithms"
        DDPG["AgentDDPG\n(Deep Deterministic Policy Gradient)"]
        TD3["AgentTD3\n(Twin Delayed DDPG)"]
        SAC["AgentSAC\n(Soft Actor-Critic)"]
        ModSAC["AgentModSAC\n(Modified SAC)"]
        REDQ["AgentREDQ\n(Randomized Ensembled Double Q-Learning)"]
        
        DDPG --> TD3
        SAC --> ModSAC
        SAC --> REDQ
    end
    
    subgraph "Policy Gradient Algorithms"
        PPO["AgentPPO\n(Proximal Policy Optimization)"]
        A2C["AgentA2C\n(Advantage Actor-Critic)"]
        DiscretePPO["AgentDiscretePPO\n(Discrete Action PPO)"]
        DiscreteA2C["AgentDiscreteA2C\n(Discrete Action A2C)"]
        
        PPO --> DiscretePPO
        A2C --> DiscreteA2C
    end
    
    subgraph "Actions"
        Discrete["Discrete Action Space"]
        Continuous["Continuous Action Space"]
    end
    
    DQN --- Discrete
    DoubleDQN --- Discrete
    D3QN --- Discrete
    
    DDPG --- Continuous
    TD3 --- Continuous
    SAC --- Continuous
    ModSAC --- Continuous
    REDQ --- Continuous
    
    PPO --- Continuous
    A2C --- Continuous
    DiscretePPO --- Discrete
    DiscreteA2C --- Discrete
```

Sources: [docs/source/algorithms/dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/dqn.rst), [docs/source/algorithms/double_dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/double_dqn.rst), [docs/source/algorithms/ppo.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ppo.rst), [docs/source/algorithms/sac.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/sac.rst), [docs/source/algorithms/ddpg.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ddpg.rst), [docs/source/algorithms/td3.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/td3.rst), [docs/source/algorithms/a2c.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/a2c.rst)

## 1. Value-Based Algorithms

Value-based algorithms learn a function that predicts the expected return (sum of rewards) for a given state or state-action pair, then use this function to derive a policy.

### DQN (Deep Q-Network)

DQN is an off-policy value-based algorithm for discrete action spaces. It uses a deep neural network to approximate a Q-function that estimates the expected return for each state-action pair.

**Key Features:**
- Experience replay
- Target network (with soft updates)
- Gradient clipping
- Support for Prioritized Experience Replay (PER)
- Optional dueling network architecture

**Example Usage:**

```python
from elegantrl.run import train_and_evaluate
from elegantrl.config import Arguments
from elegantrl.train.config import build_env
from elegantrl.agents.AgentDQN import AgentDQN

args = Arguments(env=build_env('CartPole-v0'), agent=AgentDQN())
args.cwd = 'demo_CartPole_DQN'
args.target_return = 195
args.agent.if_use_dueling = True  # Enable dueling network architecture
train_and_evaluate(args)
```

**Network Architecture:**

```mermaid
graph TD
    subgraph "DQN Architecture"
        State["State Input"] --> Net["QNet / QNetDuel"]
        Net --> QValues["Q-Values for\nEach Action"]
        QValues --> Action["Action Selection\n(argmax or ε-greedy)"]
    end
    
    subgraph "Dueling Network"
        InputState["State Input"] --> SharedLayers["Shared Feature Layers"]
        SharedLayers --> ValueStream["Value Stream\n(State Value)"]
        SharedLayers --> AdvantageStream["Advantage Stream\n(Action Advantages)"]
        ValueStream --> Combine["Combine for\nQ-Values"]
        AdvantageStream --> Combine
    end
```

Sources: [docs/source/algorithms/dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/dqn.rst)

### Double DQN

Double DQN addresses the overestimation bias in vanilla DQN by decoupling the action selection and action evaluation in the target calculation.

**Key Features:**
- Decoupled max operation in the target
- Uses online network for action selection
- Uses target network for action evaluation
- All DQN features plus improved stability

**Network Architecture:**
Double DQN uses the same network architecture as DQN but employs it differently when calculating target values.

Sources: [docs/source/algorithms/double_dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/double_dqn.rst)

## 2. Actor-Critic Algorithms

Actor-critic algorithms combine elements of both value-based and policy-based methods. They maintain both a policy (actor) and a value function (critic).

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy actor-critic algorithm for continuous action spaces. It learns a deterministic policy and uses a Q-function to evaluate that policy.

**Key Features:**
- Experience replay
- Target networks for both actor and critic
- Gradient clipping
- Support for Prioritized Experience Replay (PER)
- Ornstein-Uhlenbeck noise process for exploration

**Example Usage:**

```python
from elegantrl.run import train_and_evaluate
from elegantrl.config import Arguments
from elegantrl.train.config import build_env
from elegantrl.agents.AgentDDPG import AgentDDPG

args = Arguments(env=build_env('Pendulum-v0'), agent=AgentDDPG())
args.cwd = 'demo_Pendulum_DDPG'
args.env.target_return = -200
args.reward_scale = 2 ** -2
train_and_evaluate(args)
```

**Network Architecture:**

```mermaid
graph TD
    subgraph "DDPG Architecture"
        StateActor["State Input"] --> Actor["Actor\n(Policy Network)"]
        Actor --> DeterministicAction["Deterministic Action"]
        
        StateCritic["State Input"] --> Critic["Critic\n(Q-Network)"]
        Action["Action Input"] --> Critic
        Critic --> QValue["Q-Value"]
    end
```

Sources: [docs/source/algorithms/ddpg.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ddpg.rst)

### TD3 (Twin Delayed DDPG)

TD3 is an improved version of DDPG that addresses value overestimation with three key enhancements:
1. Clipped Double Q-Learning
2. Delayed Policy Updates
3. Target Policy Smoothing

**Key Features:**
- Two critic networks to reduce overestimation
- Delayed policy updates (update actor less frequently than critic)
- Target policy smoothing (add noise to target actions)
- All DDPG features with improved stability

**Network Architecture:**

```mermaid
graph TD
    subgraph "TD3 Architecture"
        StateActor["State Input"] --> Actor["Actor\n(Policy Network)"]
        Actor --> DeterministicAction["Deterministic Action"]
        
        StateCritic["State Input"] --> CriticTwin["CriticTwin\n(Twin Q-Networks)"]
        Action["Action Input"] --> CriticTwin
        CriticTwin --> QValue1["Q-Value 1"]
        CriticTwin --> QValue2["Q-Value 2"]
        QValue1 --> Min["min(Q1, Q2)"]
        QValue2 --> Min
    end
```

Sources: [docs/source/algorithms/td3.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/td3.rst)

### SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm that incorporates entropy regularization to encourage exploration and improve robustness.

**Key Features:**
- Entropy regularization with learnable temperature parameter
- Clipped Double Q-Learning (like TD3)
- Experience replay
- Target networks
- Support for Prioritized Experience Replay (PER)

**Example Usage:**

```python
from elegantrl.run import train_and_evaluate
from elegantrl.config import Arguments
from elegantrl.train.config import build_env
from elegantrl.agents.AgentSAC import AgentSAC

args = Arguments(env=build_env('Pendulum-v0'), agent=AgentSAC())
args.cwd = 'demo_Pendulum_SAC'
args.env.target_return = -200
args.reward_scale = 2 ** -2
train_and_evaluate(args)
```

**Network Architecture:**

```mermaid
graph TD
    subgraph "SAC Architecture"
        StateActor["State Input"] --> Actor["ActorSAC\n(Stochastic Policy)"]
        Actor --> Mean["Action Mean"]
        Actor --> LogStd["Log Std"]
        Mean --> Sample["Sample Action\n(Reparameterization)"]
        LogStd --> Sample
        
        StateCritic["State Input"] --> CriticTwin["CriticTwin\n(Twin Q-Networks)"]
        Action["Action Input"] --> CriticTwin
        CriticTwin --> QValue1["Q-Value 1"]
        CriticTwin --> QValue2["Q-Value 2"]
        QValue1 --> Min["min(Q1, Q2)"]
        QValue2 --> Min
    end
```

Sources: [docs/source/algorithms/sac.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/sac.rst)

## 3. Policy Gradient Algorithms

Policy gradient algorithms directly optimize policy parameters through gradient ascent on the expected return. In ElegantRL, the focus is on actor-critic variants of policy gradient methods.

### PPO (Proximal Policy Optimization)

PPO is an on-policy actor-critic algorithm that uses a surrogate objective function with clipping to prevent large policy updates. It works for both continuous and discrete action spaces.

**Key Features:**
- Surrogate objective with clipping
- Generalized Advantage Estimation (GAE)
- Target networks
- Gradient clipping
- Support for both continuous and discrete action spaces

**Example Usage:**

```python
from elegantrl.run import train_and_evaluate
from elegantrl.config import Arguments
from elegantrl.train.config import build_env
from elegantrl.agents.AgentPPO import AgentPPO

args = Arguments(env=build_env('BipedalWalker-v3'), agent=AgentPPO())
args.cwd = 'demo_BipedalWalker_PPO'
args.env.target_return = 300
args.reward_scale = 2 ** -2
train_and_evaluate(args)
```

**Network Architecture:**

```mermaid
graph TD
    subgraph "PPO Architecture"
        StateActor["State Input"] --> Actor["ActorPPO"]
        Actor --> Mean["Action Mean"]
        Actor --> LogStd["Log Std"]
        Mean --> Sample["Sample Action"]
        LogStd --> Sample
        
        StateCritic["State Input"] --> Critic["CriticPPO"]
        Critic --> StateValue["State Value"]
        
        subgraph "Discrete Action Version"
            StateDiscreteActor["State Input"] --> DiscreteActor["ActorDiscretePPO"]
            DiscreteActor --> ActionProbs["Action Probabilities"]
            ActionProbs --> CategoricalSample["Sample from\nCategorical Distribution"]
        end
    end
```

Sources: [docs/source/algorithms/ppo.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ppo.rst)

### A2C (Advantage Actor-Critic)

A2C is a synchronous version of the A3C algorithm that combines policy gradient with value function approximation.

**Key Features:**
- Similar to PPO but without the trust region and clipping
- Generalized Advantage Estimation (GAE)
- Target networks
- Gradient clipping
- Support for both continuous and discrete action spaces

**Note:** The ElegantRL implementation of A2C is built on the PPO codebase for simplicity, but without the trust region constraints. For most practical applications, PPO is recommended over A2C due to its better stability.

Sources: [docs/source/algorithms/a2c.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/a2c.rst)

## 4. Algorithm Feature Comparison

The following table summarizes the key features supported by each algorithm:

| Algorithm  | Action Space | Policy Type  | Experience Replay | Target Network | Gradient Clipping | PER Support | Key Innovation |
|------------|--------------|--------------|-------------------|----------------|-------------------|-------------|---------------|
| DQN        | Discrete     | Off-policy   | ✅                | ✅             | ✅               | ✅          | Deep Q-learning with replay |
| Double DQN | Discrete     | Off-policy   | ✅                | ✅             | ✅               | ✅          | Decoupled action selection/evaluation |
| DDPG       | Continuous   | Off-policy   | ✅                | ✅             | ✅               | ✅          | Deterministic policy gradient |
| TD3        | Continuous   | Off-policy   | ✅                | ✅             | ✅               | ✅          | Twin critics, delayed updates |
| SAC        | Continuous   | Off-policy   | ✅                | ✅             | ✅               | ✅          | Entropy regularization |
| PPO        | Both         | On-policy    | ❌                | ✅             | ✅               | ❌          | Clipped surrogate objective |
| A2C        | Both         | On-policy    | ❌                | ✅             | ✅               | ❌          | Synchronous advantage updates |

Sources: [docs/source/algorithms/dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/dqn.rst), [docs/source/algorithms/double_dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/double_dqn.rst), [docs/source/algorithms/ppo.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ppo.rst), [docs/source/algorithms/sac.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/sac.rst), [docs/source/algorithms/ddpg.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ddpg.rst), [docs/source/algorithms/td3.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/td3.rst), [docs/source/algorithms/a2c.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/a2c.rst)

## 5. Standard Training Workflow

The following diagram illustrates the standard workflow for training a single-agent algorithm in ElegantRL:

```mermaid
sequenceDiagram
    participant User
    participant Arguments as "Arguments Class"
    participant Algorithm as "Algorithm Agent"
    participant Trainer as "train_and_evaluate"
    participant Environment as "Environment"
    
    User->>Arguments: Configure parameters
    User->>Arguments: Set environment
    User->>Arguments: Select agent algorithm
    User->>Trainer: Pass Arguments
    Trainer->>Algorithm: Initialize agent
    Trainer->>Environment: Initialize environment
    
    loop Training Process
        Algorithm->>Environment: Select action
        Environment->>Algorithm: Return state, reward, done
        Algorithm->>Algorithm: Update policy/value networks
        Trainer->>Environment: Evaluate agent periodically
        Trainer->>Algorithm: Save best models
    end
    
    Trainer->>User: Return training results
```

Sources: [docs/source/api/config.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/api/config.rst)

## 6. Algorithm Selection Guidelines

When choosing an algorithm for your specific application, consider the following guidelines:

1. **For discrete action spaces**:
   - Start with DQN or Double DQN
   - If sample efficiency is a concern, try DQN with PER
   - For larger discrete action spaces, consider PPO with discrete actions

2. **For continuous action spaces**:
   - SAC is often the strongest general-purpose algorithm
   - TD3 is a good alternative if SAC is unstable
   - PPO is recommended if on-policy learning is required
   - DDPG is a simpler starting point but may be less stable

3. **Based on sample efficiency requirements**:
   - Off-policy algorithms (DQN, DDPG, TD3, SAC) are more sample-efficient
   - On-policy algorithms (PPO, A2C) typically require more samples but may be more stable

4. **Based on stability concerns**:
   - PPO is generally more stable and forgiving to hyperparameter choices
   - SAC and TD3 have mechanisms to address instability in off-policy learning
   - For additional stability, consider the H-term variants (see [H-term Stability Enhancement](#3.3))

Sources: [docs/source/algorithms/dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/dqn.rst), [docs/source/algorithms/double_dqn.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/double_dqn.rst), [docs/source/algorithms/ppo.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ppo.rst), [docs/source/algorithms/sac.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/sac.rst), [docs/source/algorithms/ddpg.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/ddpg.rst), [docs/source/algorithms/td3.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/td3.rst), [docs/source/algorithms/a2c.rst](https://github.com/AI4Finance-Foundation/ElegantRL/blob/master/docs/source/algorithms/a2c.rst)

---

# Page: Multi-Agent Algorithms

# Multi-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithms/maddpg.rst](docs/source/algorithms/maddpg.rst)
- [docs/source/algorithms/mappo.rst](docs/source/algorithms/mappo.rst)
- [docs/source/algorithms/matd3.rst](docs/source/algorithms/matd3.rst)
- [docs/source/algorithms/qmix.rst](docs/source/algorithms/qmix.rst)
- [docs/source/algorithms/redq.rst](docs/source/algorithms/redq.rst)
- [docs/source/algorithms/rode.rst](docs/source/algorithms/rode.rst)
- [docs/source/algorithms/vdn.rst](docs/source/algorithms/vdn.rst)

</details>



This document provides a technical overview of the multi-agent reinforcement learning (MARL) algorithms implemented in ElegantRL. Multi-agent algorithms handle environments where multiple agents interact, requiring specialized approaches for coordination, cooperation, or competition. For information about single-agent algorithms, see [Single-Agent Algorithms](#3.1).

## Multi-Agent RL Architecture in ElegantRL

ElegantRL implements multi-agent algorithms with a common architecture pattern that follows the centralized training with decentralized execution (CTDE) paradigm:

```mermaid
graph TD
    subgraph "Code Architecture"
        AgentBase["AgentBase"] --> AgentMARLBase["AgentMARLBase"]
        AgentMARLBase --> AgentMADDPG["AgentMADDPG"]
        AgentMARLBase --> AgentMAPPO["AgentMAPPO"]
        AgentMARLBase --> AgentMATD3["AgentMATD3"]
        AgentMARLBase --> AgentQMix["AgentQMix"]
        AgentMARLBase --> AgentVDN["AgentVDN"]
    end
```

Sources: Agent hierarchy as described in the system architecture diagrams

ElegantRL's multi-agent training follows the centralized training with decentralized execution paradigm:

```mermaid
flowchart TD
    subgraph "Centralized Training"
        CEnv["Environment"] --> |"Global State/Observations"| CT["Centralized Training"]
        CT --> |"Updates"| Policies["Agent Policies"]
        CT --> |"Joint Actions"| CEnv
    end
    
    subgraph "Decentralized Execution"
        Agent1["Agent 1"] --> |"Local Observation"| Policy1["Policy 1"]
        Agent2["Agent 2"] --> |"Local Observation"| Policy2["Policy 2"]
        AgentN["Agent n"] --> |"Local Observation"| PolicyN["Policy n"]
        
        Policy1 --> |"Action"| DEnv["Environment"]
        Policy2 --> |"Action"| DEnv
        PolicyN --> |"Action"| DEnv
    end
    
    Policies --> Policy1
    Policies --> Policy2
    Policies --> PolicyN
```

Sources: Implementation approach inferred from algorithm documentation files

## Implemented Algorithms

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings by using a centralized critic for each agent that conditions on all agents' observations and actions, while maintaining decentralized actors.

Key implementation details:
- Initializes `n` DDPG agents
- Each agent has its own actor and critic networks
- Updates agents individually using shared experience

```mermaid
graph LR
    subgraph "AgentMADDPG"
        Obs1["Observation 1"] --> Actor1["Actor 1"]
        Obs2["Observation 2"] --> Actor2["Actor 2"]
        
        Actor1 --> |"Action 1"| Critic1["Critic 1"]
        Actor2 --> |"Action 2"| Critic1
        
        Obs1 --> Critic1
        Obs2 --> Critic1
        
        Actor1 --> |"Action 1"| Critic2["Critic 2"]
        Actor2 --> |"Action 2"| Critic2
        
        Obs1 --> Critic2
        Obs2 --> Critic2
    end
```

Core update method:

```python
def update_net(self, buffer, batch_size, repeat_times, soft_update_tau):
    buffer.update_now_len()
    self.batch_size = batch_size
    self.update_tau = soft_update_tau
    rewards, dones, actions, observations, next_obs = buffer.sample_batch(self.batch_size)
    for index in range(self.n_agents):
        self.update_agent(rewards, dones, actions, observations, next_obs, index)

    for agent in self.agents:
        self.soft_update(agent.cri_target, agent.cri, self.update_tau)
        self.soft_update(agent.act_target, agent.act, self.update_tau)
```

Sources: [docs/source/algorithms/maddpg.rst:17-29]()

### MAPPO (Multi-Agent Proximal Policy Optimization)

MAPPO adapts PPO to multi-agent settings with shared network parameters across agents, enabling strong performance in environments like the StarCraft multi-agent challenge.

Key implementation details:
- Shared network parameters for all agents
- Implements PPO's clipped objective function
- Centralized value function and decentralized policies

The core PPO update function:

```python
def ppo_update(self, sample, update_actor=True):
    # ... [data extraction] ...
    
    # Reshape to do in a single forward pass for all steps
    values, action_log_probs, dist_entropy = self.policy.evaluate_actions(share_obs_batch,
                                                                       obs_batch, 
                                                                       rnn_states_batch, 
                                                                       rnn_states_critic_batch, 
                                                                       actions_batch, 
                                                                       masks_batch, 
                                                                       available_actions_batch,
                                                                       active_masks_batch)
    # actor update
    imp_weights = torch.exp(action_log_probs - old_action_log_probs_batch)
    surr1 = imp_weights * adv_targ
    surr2 = torch.clamp(imp_weights, 1.0 - self.clip_param, 1.0 + self.clip_param) * adv_targ
```

Sources: [docs/source/algorithms/mappo.rst:19-46]()

### QMix

QMix is a value-based method that enables centralized training of decentralized policies. It employs a neural network to estimate joint action-values as a complex non-linear combination of per-agent values while maintaining monotonicity.

Key implementation features:
- Experience replay
- Target network
- Prioritized Experience Replay (PER)
- Monotonic value function factorization

```mermaid
graph TD
    subgraph "QMix Architecture"
        Agent1["Agent Network 1"] --> |"Q-Value 1"| Mixer["Mixing Network"]
        Agent2["Agent Network 2"] --> |"Q-Value 2"| Mixer
        AgentN["Agent Network n"] --> |"Q-Value n"| Mixer
        
        GlobalState["Global State"] --> Mixer
        
        Mixer --> |"Joint Q-Value"| QTotal["Q-Total"]
    end
```

Core training function:

```python
def train(self, batch, t_env: int, episode_num: int, per_weight=None):
    # ... [data extraction] ...
    
    # Calculate estimated Q-Values
    mac_out = []
    self.mac.init_hidden(batch.batch_size)
    for t in range(batch.max_seq_length):
        agent_outs = self.mac.forward(batch, t=t)
        mac_out.append(agent_outs)
    mac_out = th.stack(mac_out, dim=1)
    
    # ... [target calculation] ...
    
    # Mix individual Q-values using the mixing network
    chosen_action_qvals = self.mixer(chosen_action_qvals, batch["state"][:, :-1])
    
    # TD error calculation and optimization
    td_error = (chosen_action_qvals - targets.detach())
    td_error2 = 0.5 * td_error.pow(2)
```

Sources: [docs/source/algorithms/qmix.rst:23-82]()

### MATD3 (Multi-Agent Twin Delayed DDPG)

MATD3 combines the improvements of TD3 with MADDPG architecture, using double centralized critics to reduce overestimation bias in multi-agent environments.

Key implementation details:
- Double critics for each agent
- Delayed policy updates
- Target policy smoothing
- Uses the same update structure as MADDPG

```python
def update_net(self, buffer, batch_size, repeat_times, soft_update_tau):
    buffer.update_now_len()
    self.batch_size = batch_size
    self.update_tau = soft_update_tau
    rewards, dones, actions, observations, next_obs = buffer.sample_batch(self.batch_size)
    for index in range(self.n_agents):
        self.update_agent(rewards, dones, actions, observations, next_obs, index)

    for agent in self.agents:
        self.soft_update(agent.cri_target, agent.cri, self.update_tau)
        self.soft_update(agent.act_target, agent.act, self.update_tau)
```

Sources: [docs/source/algorithms/matd3.rst:14-35]()

### VDN (Value Decomposition Networks)

VDN trains individual agents with a network architecture that decomposes the team value function into a simple sum of agent-wise value functions.

Key implementation details:
- Simpler architecture than QMix (linear combination of Q-values)
- Individual Q-networks for each agent
- Designed for cooperative, discrete-action scenarios

Core training function excerpt:

```python
def train(self, batch, t_env: int, episode_num: int):
    # Get the relevant quantities
    rewards = batch["reward"][:, :-1]
    actions = batch["actions"][:, :-1]
    terminated = batch["terminated"][:, :-1].float()
    mask = batch["filled"][:, :-1].float()
    mask[:, 1:] = mask[:, 1:] * (1 - terminated[:, :-1])
    avail_actions = batch["avail_actions"]

    # Calculate estimated Q-Values
    mac_out = []
    self.mac.init_hidden(batch.batch_size)
    for t in range(batch.max_seq_length):
        agent_outs = self.mac.forward(batch, t=t)
        mac_out.append(agent_outs)
    mac_out = th.stack(mac_out, dim=1)
```

Sources: [docs/source/algorithms/vdn.rst:13-40]()

## Algorithm Comparison

The following table summarizes the key characteristics of ElegantRL's multi-agent algorithms:

| Algorithm | Base | Action Space | Value Function | Key Feature |
|-----------|------|--------------|----------------|-------------|
| MADDPG    | DDPG | Continuous   | Centralized Q  | Extends DDPG with centralized critic |
| MAPPO     | PPO  | Both         | Centralized V  | Shared network parameters |
| QMix      | DQN  | Discrete     | Factorized Q   | Non-linear mixing of agent Q-values |
| MATD3     | TD3  | Continuous   | Double Q       | Reduces overestimation bias |
| VDN       | DQN  | Discrete     | Factorized Q   | Linear sum of agent Q-values |

## Implementation Architecture

The multi-agent algorithms in ElegantRL follow a consistent implementation pattern:

```mermaid
flowchart TD
    subgraph "AgentMARLBase Implementation"
        Init["__init__()"] --> |"Creates"| MultipleAgents["Multiple Agent Instances"]
        Update["update_net()"] --> |"For each agent"| UpdateAgent["update_agent()"]
        UpdateAgent --> |"Updates"| Networks["Agent Networks"]
        Networks --> |"Soft update"| TargetNetworks["Target Networks"]
        
        ExploreEnv["explore_env()"] --> |"For each agent"| SelectAction["select_action()"]
        SelectAction --> |"Returns"| JointAction["Joint Action"]
    end
```

Sources: Implementation pattern derived from algorithm documentation files

## Usage Example

Here's a simplified example of how to use a multi-agent algorithm in ElegantRL:

```python
from elegantrl.run import train_and_evaluate
from elegantrl.config import Arguments
from elegantrl.train.config import build_env
from elegantrl.agents.AgentMADDPG import AgentMADDPG

# Create multi-agent environment
env = build_env('MultiAgentEnv-v0')

# Initialize MADDPG agent
args = Arguments(env=env, agent=AgentMADDPG())
args.cwd = 'demo_MADDPG'

# Train
train_and_evaluate(args)
```

For more details on training configuration, see [Training System](#4) and [Configuration System](#4.1).

## Networks

Multi-agent algorithms use specialized network architectures:

- **MADDPG/MATD3**: Use `Actor` and `Critic`/`CriticTwin` networks
- **MAPPO**: Use `ActorMAPPO` and `CriticMAPPO` networks
- **QMix**: Uses `QMix` network for mixing individual Q-values
- **VDN**: Uses `VDN` network for simple additive value decomposition

Each agent typically has its own actor network for decentralized execution, while critics (value functions) may be centralized or structured to combine individual agent values.

Sources: [docs/source/algorithms/maddpg.rst:37-45](), [docs/source/algorithms/mappo.rst:51-61](), [docs/source/algorithms/qmix.rst:97-106](), [docs/source/algorithms/vdn.rst:49-54]()

---

# Page: H-term Stability Enhancement

# H-term Stability Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/about/cloud.rst](docs/source/about/cloud.rst)
- [docs/source/about/overview.rst](docs/source/about/overview.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/hterm.rst](docs/source/tutorial/hterm.rst)
- [examples/plan_BipedalWalker-v3.py](examples/plan_BipedalWalker-v3.py)
- [examples/plan_DDPG_H.py](examples/plan_DDPG_H.py)
- [examples/plan_Hopper-v2_H.py](examples/plan_Hopper-v2_H.py)
- [examples/plan_Isaac_Gym.py](examples/plan_Isaac_Gym.py)
- [examples/plan_PPO_H.py](examples/plan_PPO_H.py)
- [requirements.txt](requirements.txt)
- [tutorial_Pendulum_v1.ipynb](tutorial_Pendulum_v1.ipynb)

</details>



## Purpose and Overview

The H-term (Hamiltonian-term) Stability Enhancement is a feature within ElegantRL that improves the stability of reinforcement learning algorithms. It serves as an add-on regularization technique that can be applied to model-free DRL algorithms such as PPO, SAC, and DDPG. By introducing physical principles derived from Hamiltonian mechanics, H-term enables more stable learning while leveraging ElegantRL's parallel computing capabilities.

This document explains the theoretical foundation of H-term, its implementation details, configuration parameters, and performance benefits. For information about specific algorithms that can use H-term, see [Single-Agent Algorithms](#3.1).

Sources: [docs/source/tutorial/hterm.rst:4-8](), [docs/source/about/overview.rst:17-23]()

## Theoretical Background

### From Bellman Equation to Hamiltonian

In standard reinforcement learning, the Bellman equation defines the optimality condition for Markov Decision Processes:

![Bellman Equation](docs/source/tutorial/hterm.rst:10-14)

This recursive equation can be transformed through a variational approach into a Hamiltonian equation, effectively recasting the reinforcement learning problem as finding the "minimum energy state" of a physical system.

```mermaid
flowchart LR
    subgraph "Mathematical Transformation"
        direction TB
        B["Bellman Equation"] --> |"Variational Approach"| H["Hamiltonian Equation"]
        H --> |"Optimization Objective"| E["Minimum Energy State"]
    end

    subgraph "Learning Goals"
        direction TB
        MR["Maximize Reward\n(Standard RL)"] -.-> B
        MS["Minimize System Energy\n(H-term)"] -.-> H
    end
```

Sources: [docs/source/tutorial/hterm.rst:10-26]()

### Implementation as an Enhancement

The implementation of H-term is straightforward despite its complex mathematical foundation. It adds an additional update step to the policy network in order to minimize the H-term, focusing on sequential information from trajectories rather than single-step transitions.

```mermaid
flowchart TD
    subgraph "Standard Actor-Critic"
        A1["Actor Network Update"] --> |"Maximize Expected Return"| R1["Standard Policy Gradient"]
        C1["Critic Network Update"] --> |"Minimize TD Error"| V1["Value Function Learning"]
    end
    
    subgraph "H-term Enhanced Actor-Critic"
        A2["Actor Network Update"] --> |"Maximize Expected Return"| R2["Standard Policy Gradient"]
        A2 --> |"Minimize H-term"| H["Hamiltonian Regularization"]
        C2["Critic Network Update"] --> |"Minimize TD Error"| V2["Value Function Learning"]
    end
    
    subgraph "Key Differences"
        T["Trajectory-based\noptimization"] --> H
        P["Parallel computation\nfor stability"] --> H
    end
```

Sources: [docs/source/tutorial/hterm.rst:28-38]()

## Algorithm Implementations

ElegantRL provides H-term enhanced versions of several popular reinforcement learning algorithms. These implementations extend the base agents with H-term functionality.

```mermaid
graph TD
    subgraph "Standard Agents"
        AgentPPO["AgentPPO"]
        AgentSAC["AgentSAC"]
        AgentDDPG["AgentDDPG"]
    end

    subgraph "H-term Enhanced Agents"
        AgentPPO_H["AgentPPOHterm"]
        AgentSAC_H["AgentSACHterm"]
        AgentDDPG_H["AgentDDPGHterm"]
    end

    AgentPPO --> AgentPPO_H
    AgentSAC --> AgentSAC_H
    AgentDDPG --> AgentDDPG_H
    
    H["H-term\nRegularization"] --> AgentPPO_H
    H --> AgentSAC_H
    H --> AgentDDPG_H
```

Sources: [examples/plan_DDPG_H.py:6](), [examples/plan_PPO_H.py:6](), [examples/plan_Hopper-v2_H.py:14]()

## Configuration Parameters

The H-term enhancement introduces several configurable parameters that control its behavior:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `h_term_lambda` | Weight of the H-term regularization | 2^-3 to 2^-16 |
| `h_term_k_step` | Length of each trajectory to use | 4 to 64 |
| `h_term_drop_rate` | Rate at which to drop trajectories | 2^-2 to 2^-4 |
| `h_term_update_gap` | Frequency of H-term updates | 1 to 2 |
| `act_update_gap` | Frequency of actor network updates | 1 |

These parameters allow for fine-tuning the H-term enhancement to specific environments and algorithms. Lower values for `h_term_lambda` apply gentler regularization, while larger values for `h_term_k_step` consider longer trajectory sequences at the cost of more computation.

Sources: [examples/plan_PPO_H.py:53-57](), [examples/plan_DDPG_H.py:47-52](), [examples/plan_Hopper-v2_H.py:44]()

## Performance Benefits

The primary benefits of H-term enhancement are improved stability and reduced variance in performance. According to benchmarks on environments like Hopper-v2, H-term substantially reduces performance variance compared to Stable-Baseline3 implementations.

```mermaid
graph LR
    subgraph "Performance Comparison"
        direction TB
        
        subgraph "Stability"
            SB3["Stable-Baseline3"] --> |"Higher Variance"| HV["Performance\nFluctuation"]
            ERL["ElegantRL with H-term"] --> |"Lower Variance"| LS["Consistent\nPerformance"]
        end
        
        subgraph "Speed"
            SB3T["Stable-Baseline3 Training"] --> |"5M Samples"| ST["Standard\nTraining Time"]
            ERLT["ElegantRL with H-term Training"] --> |"5M Samples"| FT["~6x Faster\nTraining Time"]
        end
    end
```

Sources: [docs/source/tutorial/hterm.rst:40-54]()

## Computing Resource Considerations

The H-term enhancement trades computing power for stability. It is compute-intensive because it processes multiple trajectories rather than just single-step transitions. This computational cost is controlled by:

1. L - The number of selected trajectories
2. K - The length of each trajectory (controlled by `h_term_k_step`)

ElegantRL is designed to fully support parallel computing, from a single GPU to hundreds of GPUs, which makes the additional computational demands of H-term practical in real-world applications.

Sources: [docs/source/tutorial/hterm.rst:37-38]()

## Usage Example

To use H-term enhanced agents, you need to import the appropriate H-term variant of the agent and configure the H-term specific parameters:

For PPO with H-term:

```python
from elegantrl.agents.AgentPPO import AgentPPOHterm

# Configure H-term parameters
args.h_term_drop_rate = 2 ** -2  # Drop rate for trajectory selection
args.h_term_lambda = 2 ** -3     # Weight of H-term regularization
args.h_term_k_step = 64          # Length of trajectories to consider
```

The example configurations for different environments can be found in the example files for specific environment-algorithm combinations.

Sources: [examples/plan_Hopper-v2_H.py:12-44](), [examples/plan_PPO_H.py:53-57](), [examples/plan_DDPG_H.py:47-52]()

## Integration with ElegantRL Architecture

H-term is part of ElegantRL's strategy to leverage computing resources for better performance. It fits into the larger architecture as an extension that enhances the core agent implementations:

```mermaid
flowchart TB
    subgraph "ElegantRL Architecture"
        direction TB
        
        subgraph "Core Library"
            BaseAgent["Agent Base Classes"]
            Training["Training System"]
            ReplayBuffer["Replay Buffer"]
        end
        
        subgraph "Algorithms"
            direction LR
            AgentPPO["AgentPPO"]
            AgentSAC["AgentSAC"] 
            AgentDDPG["AgentDDPG"]
        end
        
        subgraph "H-term Extension"
            direction TB
            HTermReg["Hamiltonian Regularization"]
            TrajOpt["Trajectory Optimization"]
        end
        
        BaseAgent --> Algorithms
        HTermReg --> AgentPPO_H["AgentPPOHterm"]
        HTermReg --> AgentSAC_H["AgentSACHterm"]
        HTermReg --> AgentDDPG_H["AgentDDPGHterm"]
        
        AgentPPO --> AgentPPO_H
        AgentSAC --> AgentSAC_H
        AgentDDPG --> AgentDDPG_H
        
        Training --> BaseAgent
        Training --> ReplayBuffer
    end
```

Sources: [docs/source/about/overview.rst:23](), [examples/plan_DDPG_H.py:6](), [examples/plan_PPO_H.py:6]()

## Conclusion

The H-term Stability Enhancement is a powerful technique that improves the stability of reinforcement learning algorithms by incorporating principles from physics. By adding Hamiltonian regularization, ElegantRL achieves more consistent performance with reduced variance. While it requires additional computational resources, the parallel computing capabilities of ElegantRL make this trade-off practical for many applications.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/__init__.py](elegantrl/__init__.py)
- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)

</details>



The Training System in ElegantRL provides a framework for training reinforcement learning agents with various algorithms, supporting both single-process and distributed training across multiple CPUs and GPUs. This system handles the core training loop, experience collection, network updating, and agent evaluation.

For details about specific algorithms, see [Algorithms](#3), and for information about the configuration system, see [Configuration System](#4.1).

## Overview

The training system coordinates the iterative process of agent-environment interaction, experience collection, and policy improvement. It supports both on-policy and off-policy algorithms, enabling efficient training of various RL approaches from simple DQN to complex PPO and SAC implementations.

```mermaid
flowchart TD
    subgraph "Training Entry Points"
        TrainAgentEntryPoint["train_agent()"]
        SingleProcess["train_agent_single_process()"]
        MultiProcess["train_agent_multiprocessing()"]
        MultiGPU["train_agent_multiprocessing_multi_gpu()"]
        
        TrainAgentEntryPoint --> |"if_single_process=True"| SingleProcess
        TrainAgentEntryPoint --> |"if_single_process=False\nlearner_gpu_ids=()"| MultiProcess
        TrainAgentEntryPoint --> |"if_single_process=False\nlearner_gpu_ids != ()"| MultiGPU
    end
    
    subgraph "Single Process Flow"
        Config --> Env
        Config --> Agent
        Agent --> Buffer
        Agent --> Explore["explore_env()"]
        Explore --> Buffer["ReplayBuffer\nor Direct Buffer"]
        Buffer --> Update["update_net()"]
        Update --> Agent
        Agent --> Evaluator
        Evaluator --> SaveModel["Save Model"]
    end
    
    subgraph "Multi-Process Flow"
        MPConfig["Config"] --> MPPipes["Setup Pipes"]
        MPPipes --> LearnerProc["Learner Process"]
        MPPipes --> WorkerProcs["Worker Processes"]
        MPPipes --> EvalProc["Evaluator Process"]
        
        WorkerProcs --> |"send experiences"| LearnerProc
        LearnerProc --> |"send actor"| WorkerProcs
        LearnerProc --> |"send actor & stats"| EvalProc
        EvalProc --> |"send if_train signal"| LearnerProc
    end
```

Sources: [elegantrl/train/run.py:25-36](), [elegantrl/train/run.py:39-139](), [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:176-202]()

## Training Process Components

### Single-Process Training

The single-process training function (`train_agent_single_process`) handles the complete training loop in a sequential manner:

1. Initialize environment, agent, and evaluator
2. Set up replay buffer for off-policy algorithms
3. Execute the main training loop:
   - Collect experiences through agent-environment interaction
   - Store experiences in the buffer
   - Update agent's networks using collected experiences
   - Evaluate agent periodically and save checkpoints

```mermaid
sequenceDiagram
    participant Config
    participant Agent
    participant Environment
    participant Buffer as ReplayBuffer/Buffer
    participant Evaluator
    
    Config->>Environment: build_env()
    Config->>Agent: agent_class()
    Config->>Buffer: initialize
    Config->>Evaluator: initialize
    
    loop Training Loop
        Agent->>Environment: explore_env(env, horizon_len)
        Environment->>Agent: states, actions, rewards, etc.
        Agent->>Buffer: update(buffer_items) or buffer[:] = buffer_items
        
        Agent->>Agent: update_net(buffer)
        
        Evaluator->>Agent: evaluate_and_save(actor, steps, exp_r)
        Evaluator->>Evaluator: Check termination conditions
    end
    
    Agent->>Agent: save_or_load_agent(cwd, if_save=True)
    Buffer->>Buffer: save_or_load_history(cwd, if_save=True)
```

Sources: [elegantrl/train/run.py:39-139]()

### Multi-Process Training

The multi-process training functions use a more complex architecture with separate processes:

#### Process Types:

1. **Learner Process**: Responsible for network updates
   - Receives experiences from worker processes
   - Updates agent networks
   - Sends updated actor model to workers and evaluator

2. **Worker Processes**: Handle environment interaction
   - Collect experiences with the current policy
   - Send experiences to the learner process
   - Receive updated policy from learner

3. **Evaluator Process**: Assesses agent performance
   - Evaluates agent using the latest policy
   - Saves model checkpoints
   - Determines when to stop training

```mermaid
flowchart LR
    subgraph "Multi-Processing Architecture"
        direction TB
        
        subgraph "Worker Processes"
            Worker1["Worker 1"]
            Worker2["Worker 2"]
            WorkerN["Worker N"]
        end
        
        subgraph "Learner Process"
            Learner["Learner"]
            AgentNetworks["Agent Networks"]
            Buffer["Replay Buffer"]
            
            Learner --- AgentNetworks
            Learner --- Buffer
        end
        
        subgraph "Evaluator Process"
            Evaluator["Evaluator"]
            ModelStorage["Model Storage"]
            
            Evaluator --- ModelStorage
        end
        
        Worker1 -->|"Experiences"| Learner
        Worker2 -->|"Experiences"| Learner
        WorkerN -->|"Experiences"| Learner
        
        Learner -->|"Updated Actor"| Worker1
        Learner -->|"Updated Actor"| Worker2
        Learner -->|"Updated Actor"| WorkerN
        
        Learner -->|"Actor & Stats"| Evaluator
        Evaluator -->|"Training Signal"| Learner
    end
```

Sources: [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:176-202](), [elegantrl/train/run.py:205-357](), [elegantrl/train/run.py:360-417](), [elegantrl/train/run.py:420-474]()

### Multi-GPU Training

For multi-GPU training, the system extends the multi-process architecture to utilize multiple GPUs:

1. Each GPU runs a separate learner process
2. Learners communicate with each other to share experiences
3. Each learner has its own set of worker processes
4. Training is distributed across GPUs for better resource utilization

```mermaid
flowchart TD
    subgraph "Multi-GPU Architecture"
        direction TB
        
        subgraph "GPU 0"
            Learner0["Learner 0"]
            Workers0["Workers"]
            Eval0["Evaluator"]
            
            Workers0 -->|"Experiences"| Learner0
            Learner0 -->|"Actor"| Workers0
            Learner0 -->|"Actor & Stats"| Eval0
            Eval0 -->|"Training Signal"| Learner0
        end
        
        subgraph "GPU 1"
            Learner1["Learner 1"]
            Workers1["Workers"]
            Eval1["Evaluator"]
            
            Workers1 -->|"Experiences"| Learner1
            Learner1 -->|"Actor"| Workers1
            Learner1 -->|"Actor & Stats"| Eval1
            Eval1 -->|"Training Signal"| Learner1
        end
        
        subgraph "GPU N"
            LearnerN["Learner N"]
            WorkersN["Workers"]
            EvalN["Evaluator"]
            
            WorkersN -->|"Experiences"| LearnerN
            LearnerN -->|"Actor"| WorkersN
            LearnerN -->|"Actor & Stats"| EvalN
            EvalN -->|"Training Signal"| LearnerN
        end
        
        Learner0 <-->|"Experience Sharing"| Learner1
        Learner1 <-->|"Experience Sharing"| LearnerN
        Learner0 <-->|"Experience Sharing"| LearnerN
    end
```

Sources: [elegantrl/train/run.py:165-202]()

## Key Components in Detail

### Agent Exploration

Agents use the `explore_env` method to interact with environments and collect experiences:

```mermaid
flowchart TD
    subgraph "Agent Exploration"
        direction TB
        
        AgentBase["AgentBase.explore_env()"]
        
        AgentBase -->|"if_vec_env=False"| ExploreOneEnv["_explore_one_env()"]
        AgentBase -->|"if_vec_env=True"| ExploreVecEnv["_explore_vec_env()"]
        
        ExploreOneEnv -->|"1. Get action"| ExploreAction["explore_action()"]
        ExploreOneEnv -->|"2. Take step"| EnvStep["env.step()"]
        ExploreOneEnv -->|"3. Collect"| ReturnItems["return (states, actions, rewards, undones, unmasks)"]
        
        ExploreVecEnv -->|"1. Get batch actions"| VecAction["explore_action()"]
        ExploreVecEnv -->|"2. Take parallel steps"| VecStep["env.step()"]
        ExploreVecEnv -->|"3. Collect"| ReturnVecItems["return (states, actions, rewards, undones, unmasks)"]
    end
```

Sources: [elegantrl/agents/AgentBase.py:70-170]()

### Network Updates

The `update_net` method handles network updates using collected experiences:

```mermaid
flowchart TD
    subgraph "Network Update Process"
        direction TB
        
        UpdateNet["AgentBase.update_net()"]
        
        UpdateNet -->|"1. Prepare Data"| ProcessBuffer["Process buffer data"]
        ProcessBuffer -->|"if lambda_fit_cum_r != 0"| UpdateCumR["update_cum_rewards()"]
        
        ProcessBuffer -->|"2. Loop through batches"| UpdateLoop["for update_t in range(update_times)"]
        UpdateLoop -->|"3. Calculate objectives"| UpdateObj["update_objectives()"]
        
        UpdateObj -->|"4. Calculate critic loss"| CriticLoss["obj_critic"]
        UpdateObj -->|"5. Update critic"| UpdateCritic["optimizer_backward(cri_optimizer, obj_critic)"]
        UpdateObj -->|"6. Soft update target"| SoftUpdate["soft_update(cri_target, cri, tau)"]
        
        UpdateObj -->|"7. Calculate actor loss"| ActorLoss["obj_actor"]
        UpdateObj -->|"8. Update actor"| UpdateActor["optimizer_backward(act_optimizer, -obj_actor)"]
        UpdateObj -->|"9. Soft update target"| SoftUpdateActor["soft_update(act_target, act, tau)"]
    end
```

Sources: [elegantrl/agents/AgentBase.py:172-224](), [elegantrl/agents/AgentPPO.py:135-171](), [elegantrl/agents/AgentSAC.py:42-86]()

### Replay Buffer Management

The replay buffer stores and manages transitions for experience replay in off-policy algorithms:

```mermaid
flowchart LR
    subgraph "Replay Buffer Management"
        direction TB
        
        Buffer["ReplayBuffer"]
        
        subgraph "Buffer Structure"
            States["states: Tensor[max_size, num_seqs, state_dim]"]
            Actions["actions: Tensor[max_size, num_seqs, action_dim]"]
            Rewards["rewards: Tensor[max_size, num_seqs]"]
            Undones["undones: Tensor[max_size, num_seqs]"]
            Unmasks["unmasks: Tensor[max_size, num_seqs]"]
        end
        
        Buffer -->|"update(items)"| UpdateBuffer["Store new experiences"]
        Buffer -->|"sample(batch_size)"| SampleBuffer["Sample random batch"]
        Buffer -->|"sample_for_per(batch_size)"| SamplePER["Prioritized sampling"]
        
        UpdateBuffer --> CircularBuffer["Handle circular buffer logic"]
        
        SamplePER --> SumTree["Use SumTree for PER"]
        SamplePER --> IsWeights["Calculate importance weights"]
        
        Buffer -->|"save_or_load_history()"| SaveLoad["Save/Load buffer state"]
    end
```

Sources: [elegantrl/train/replay_buffer.py:11-224]()

### Evaluator System

The evaluator assesses agent performance, saves models, and manages the training progress:

```mermaid
flowchart TD
    subgraph "Evaluator System"
        direction TB
        
        Evaluator["Evaluator"]
        
        Evaluator -->|"evaluate_and_save()"| EvalAgent["Evaluate agent performance"]
        EvalAgent --> GetRewards["get_cumulative_rewards_and_step()"]
        EvalAgent --> RecordMetrics["Record metrics"]
        
        RecordMetrics --> SaveModel["Save model if improved"]
        RecordMetrics --> UpdateTensorboard["Update tensorboard (optional)"]
        
        Evaluator -->|"save_training_curve_jpg()"| PlotCurve["Generate learning curve"]
    end
```

Sources: [elegantrl/train/evaluator.py:12-156]()

## Training Process Flow

The complete training process combines all these components into a coordinated workflow:

### Single Process Flow

```mermaid
sequenceDiagram
    participant Config as Config
    participant Env as Environment
    participant Agent as Agent
    participant Buffer as ReplayBuffer
    participant Evaluator as Evaluator
    
    Config->>Env: build_env()
    Config->>Agent: agent_class()
    Config->>Buffer: Initialize (if off-policy)
    Config->>Evaluator: Initialize
    
    loop Training Loop
        Agent->>Env: explore_env(horizon_len)
        Env->>Agent: Return states, actions, rewards, etc.
        
        alt Off-Policy Algorithm
            Agent->>Buffer: buffer.update(buffer_items)
        else On-Policy Algorithm
            Agent->>Buffer: buffer[:] = buffer_items
        end
        
        Agent->>Agent: update_net(buffer)
        Agent->>Evaluator: evaluate_and_save(actor, steps, exp_r, logging_tuple)
        Evaluator->>Evaluator: Check termination conditions
    end
    
    Evaluator->>Evaluator: save_training_curve_jpg()
    Agent->>Agent: save_or_load_agent(cwd, if_save=True)
    Buffer->>Buffer: save_or_load_history(cwd, if_save=True) (if off-policy)
```

Sources: [elegantrl/train/run.py:39-139]()

### Multi-Process Flow

```mermaid
sequenceDiagram
    participant Worker as Worker Processes
    participant Learner as Learner Process
    participant Evaluator as Evaluator Process
    
    par Workers
        loop Worker Loop
            Learner->>Worker: Send actor
            Worker->>Worker: explore_env(horizon_len)
            Worker->>Learner: Send buffer_items, last_state
        end
    end
    
    par Learner
        loop Learner Loop
            Worker->>Learner: Receive buffer_items, last_state
            Learner->>Learner: Update buffer
            Learner->>Learner: update_net(buffer)
            Learner->>Evaluator: Send actor, steps, exp_r, logging_tuple
            Evaluator->>Learner: Send if_train signal
        end
    end
    
    par Evaluator
        loop Evaluator Loop
            Learner->>Evaluator: Receive actor, steps, exp_r, logging_tuple
            Evaluator->>Evaluator: evaluate_and_save(actor, steps, exp_r, logging_tuple)
            Evaluator->>Evaluator: Check termination conditions
            Evaluator->>Learner: Send if_train signal
        end
    end
```

Sources: [elegantrl/train/run.py:141-173](), [elegantrl/train/run.py:205-357](), [elegantrl/train/run.py:360-417](), [elegantrl/train/run.py:420-474]()

## Training Configuration

The training system is highly configurable through the `Config` class, which manages parameters for:

| Category | Parameters | Description |
|----------|------------|-------------|
| **Environment** | `env_class`, `env_args`, `num_envs` | Environment configuration and vectorization |
| **Agent** | `agent_class`, `net_dims`, `learning_rate` | Agent algorithm and network architecture |
| **Training** | `batch_size`, `horizon_len`, `buffer_size`, `repeat_times` | Core training parameters |
| **Reward** | `gamma`, `reward_scale` | Reward discount and scaling |
| **Device** | `gpu_id`, `num_workers`, `learner_gpu_ids` | Hardware utilization settings |
| **Evaluation** | `eval_times`, `eval_per_step`, `break_step` | Evaluation frequency and stopping criteria |

Sources: [elegantrl/train/config.py:10-115]()

## Conclusion

The ElegantRL training system provides a flexible and scalable framework for reinforcement learning research and applications. Its modular design supports a wide range of algorithms, from value-based methods like DQN to policy gradient approaches like PPO and actor-critic methods like SAC. The system's parallelization capabilities enable efficient utilization of computational resources, while its evaluation and visualization tools facilitate monitoring and analysis of training progress.

For practical usage examples, see the various algorithm implementations in [Single-Agent Algorithms](#3.1) and [Multi-Agent Algorithms](#3.2), as well as the configuration options in [Configuration System](#4.1).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithms/a2c.rst](docs/source/algorithms/a2c.rst)
- [docs/source/algorithms/ddpg.rst](docs/source/algorithms/ddpg.rst)
- [docs/source/algorithms/double_dqn.rst](docs/source/algorithms/double_dqn.rst)
- [docs/source/algorithms/dqn.rst](docs/source/algorithms/dqn.rst)
- [docs/source/algorithms/ppo.rst](docs/source/algorithms/ppo.rst)
- [docs/source/algorithms/sac.rst](docs/source/algorithms/sac.rst)
- [docs/source/algorithms/td3.rst](docs/source/algorithms/td3.rst)
- [docs/source/api/config.rst](docs/source/api/config.rst)
- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)
- [examples/tutorial_Hopper-v3.py](examples/tutorial_Hopper-v3.py)
- [examples/tutorial_LunarLanderContinous-v2.py](examples/tutorial_LunarLanderContinous-v2.py)
- [tutorial_BipedalWalker_v3.ipynb](tutorial_BipedalWalker_v3.ipynb)
- [tutorial_LunarLanderContinuous_v2.ipynb](tutorial_LunarLanderContinuous_v2.ipynb)

</details>



The Configuration System in ElegantRL provides a centralized way to configure all aspects of reinforcement learning experiments, from environment settings to agent hyperparameters and training workflow options. This system revolves around the `Config` class which serves as a single source of truth for configuration parameters throughout the training process.

For information about training execution, see [Training System](#4). For details about replay buffer configuration, see [Replay Buffer](#4.2).

## Overview

The Configuration System is designed to make it easy to:

1. Set up training environments with appropriate parameters
2. Configure agents with suitable hyperparameters
3. Control training execution flow and evaluation
4. Manage hardware resources (GPUs, workers, etc.)

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["Config Class"]
        Args["Arguments Class (Alias)"]
        EnvBuilder["build_env()"]
    end
    
    Config --> |"initializes"| Agent["Agent"]
    Config --> |"configures"| Environment["Environment"]
    Config --> |"sets up"| Training["Training Process"]
    Config --> |"configures"| Evaluator["Evaluator"]
    Config --> |"configures"| Buffer["Replay Buffer"]
    
    EnvBuilder --> Environment
    Args --> Config
```

Sources: [elegantrl/train/config.py:10-116](elegantrl/train/config.py:10-116), [elegantrl/train/run.py:25-36](elegantrl/train/run.py:25-36)

## The Config Class

The `Config` class is the foundation of the configuration system. It centralizes all parameters needed for a reinforcement learning experiment.

```mermaid
classDiagram
    class Config {
        +agent_class
        +env_class
        +env_args
        +env_name
        +num_envs
        +state_dim
        +action_dim
        +if_discrete
        
        +gamma
        +reward_scale
        
        +net_dims
        +learning_rate
        +batch_size
        +buffer_size
        +horizon_len
        
        +gpu_id
        +num_workers
        +learner_gpu_ids
        
        +cwd
        +eval_times
        +break_step
        
        +init_before_training()
        +get_if_off_policy()
        +print_config()
    }
```

The parameters in `Config` can be grouped into several categories:

### Environment Configuration
These parameters define the environment behavior:
- `env_class`: Environment class (typically from OpenAI Gym)
- `env_args`: Dictionary with environment parameters
- `env_name`: Name of the environment
- `num_envs`: Number of environments (for vectorized environments)
- `max_step`: Maximum steps per episode
- `state_dim`: Dimension of the state space
- `action_dim`: Dimension of the action space
- `if_discrete`: Whether the action space is discrete

### Agent Configuration
Parameters that define the agent behavior:
- `agent_class`: The reinforcement learning algorithm class
- `if_off_policy`: Whether the agent is off-policy or on-policy
- `net_dims`: Dimensions of neural network layers (e.g., `[128, 128]`)

### Training Hyperparameters
Parameters that control the training process:
- `gamma`: Discount factor for future rewards
- `reward_scale`: Scaling factor for rewards
- `learning_rate`: Learning rate for optimizer
- `clip_grad_norm`: Gradient clipping threshold
- `soft_update_tau`: Tau parameter for target network updates
- `batch_size`: Batch size for training updates
- `horizon_len`: Length of collected trajectories
- `buffer_size`: Size of the replay buffer (for off-policy)
- `repeat_times`: Times to repeat training on each batch

### Hardware Configuration
Parameters for hardware resource allocation:
- `gpu_id`: ID of the GPU to use
- `num_workers`: Number of worker processes
- `num_threads`: Number of CPU threads
- `learner_gpu_ids`: GPU IDs for multi-GPU training

### Evaluation Parameters
Parameters for evaluation during training:
- `cwd`: Current working directory for saving models
- `eval_times`: Number of episodes to run during evaluation
- `eval_per_step`: Frequency of evaluation (in steps)
- `break_step`: Maximum training steps
- `break_score`: Stop training when this score is reached

Sources: [elegantrl/train/config.py:10-116](elegantrl/train/config.py:10-116)

## Initialization and Default Values

The `Config` class sets sensible default values for many parameters. During initialization, it determines whether the agent is off-policy or on-policy and sets defaults accordingly:

```python
# For off-policy algorithms (DQN, DDPG, SAC, TD3)
self.batch_size = int(64)  
self.horizon_len = int(512)  
self.buffer_size = int(1e6)  
self.repeat_times = 1.0  

# For on-policy algorithms (PPO, A2C)
self.batch_size = int(128)  
self.horizon_len = int(2048)  
self.buffer_size = None  
self.repeat_times = 8.0  
```

The `init_before_training()` method handles additional setup steps:
- Sets random seeds for reproducibility
- Configures the working directory for model saving
- Creates the directory or removes it if requested

Sources: [elegantrl/train/config.py:45-84](elegantrl/train/config.py:45-84), [elegantrl/train/config.py:85-107](elegantrl/train/config.py:85-107)

## Usage Examples

### Basic Configuration

```python
from elegantrl.train.config import Config
from elegantrl.agents import AgentPPO
import gym

# Create environment arguments
env_args = {
    'env_name': 'CartPole-v1',
    'max_step': 500,
    'state_dim': 4,
    'action_dim': 2,
    'if_discrete': True,
}

# Initialize configuration with agent and environment
args = Config(agent_class=AgentPPO, env_class=gym.make, env_args=env_args)

# Customize training parameters
args.learning_rate = 2e-4
args.batch_size = 256
args.net_dims = [64, 32]  # Hidden layer dimensions
args.break_step = 100000  # Stop after 100k steps
```

### Integration with Training System

```python
from elegantrl.train.run import train_agent

# Continue with configuration from above
args.cwd = './cartpole_experiment'  # Set working directory
args.gpu_id = 0  # Use GPU 0
args.num_workers = 4  # Use 4 worker processes

# Start training with the configuration
train_agent(args=args)
```

Sources: [examples/tutorial_LunarLanderContinous-v2.py:10-28](examples/tutorial_LunarLanderContinous-v2.py:10-28), [tutorial_BipedalWalker_v3.ipynb:147-189](tutorial_BipedalWalker_v3.ipynb:147-189)

## Environment Building

The configuration system includes a utility function `build_env()` that creates environments based on configuration:

```python
from elegantrl.train.config import build_env

# Create an environment using the configuration
env = build_env(env_class=args.env_class, env_args=args.env_args, gpu_id=args.gpu_id)
```

This function handles:
- Creating standard or vectorized environments
- Setting GPU IDs for environments that support it
- Attaching standardized attributes to the environment

For vectorized environments, `build_env()` creates multiple sub-environments for parallel simulation, improving training efficiency.

Sources: [elegantrl/train/config.py:118-136](elegantrl/train/config.py:118-136), [elegantrl/train/config.py:212-311](elegantrl/train/config.py:212-311)

## Configuration Flow in Training

The following diagram illustrates how configuration flows through the training process:

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Agent
    participant Environment
    participant Trainer
    participant Evaluator
    
    User->>Config: Create with agent_class, env_class, env_args
    User->>Config: Customize parameters
    
    Trainer->>Config: init_before_training()
    Trainer->>Environment: build_env(env_class, env_args)
    Trainer->>Agent: agent_class(net_dims, state_dim, action_dim, args)
    Trainer->>Evaluator: Initialize(env, args)
    
    loop Training Loop
        Agent->>Environment: Explore
        Environment->>Agent: States, rewards
        Agent->>Agent: Update networks
        Evaluator->>Agent: Evaluate periodically
        Evaluator->>Evaluator: Save best models
    end
```

Sources: [elegantrl/train/run.py:39-138](elegantrl/train/run.py:39-138), [elegantrl/agents/AgentBase.py:15-42](elegantrl/agents/AgentBase.py:15-42)

## Agent Configuration

When an agent is initialized, it extracts all necessary parameters from the `Config` object:

```python
def __init__(self, net_dims: [int], state_dim: int, action_dim: int, gpu_id: int = 0, args: Config = Config()):
    self.if_discrete = args.if_discrete
    self.if_off_policy = args.if_off_policy
    
    self.gamma = args.gamma  # discount factor
    self.batch_size = args.batch_size  # batch size for sampling
    self.repeat_times = args.repeat_times  # times to repeat training
    self.reward_scale = args.reward_scale  # reward scaling
    self.learning_rate = args.learning_rate  # learning rate
    self.clip_grad_norm = args.clip_grad_norm  # gradient clipping
    # ... and more parameters
```

Different agent classes may use different subsets of the configuration parameters, but they all follow the same pattern of extracting their required parameters from the `Config` object.

Sources: [elegantrl/agents/AgentBase.py:26-64](elegantrl/agents/AgentBase.py:26-64)

## Algorithm-Specific Configuration

Different reinforcement learning algorithms require different hyperparameters. The configuration system handles this by providing general parameters that all algorithms use, while specific algorithms may read additional parameters through `getattr()` with defaults:

```python
# Example from AgentPPO
self.ratio_clip = getattr(args, "ratio_clip", 0.25)
self.lambda_gae_adv = getattr(args, "lambda_gae_adv", 0.95)
self.lambda_entropy = getattr(args, "lambda_entropy", 0.001)

# Example from AgentTD3
self.update_freq = getattr(args, 'update_freq', 2)
self.num_ensembles = getattr(args, 'num_ensembles', 8)
self.policy_noise_std = getattr(args, 'policy_noise_std', 0.10)
```

This approach allows the configuration system to remain flexible while supporting algorithm-specific parameters.

Sources: [elegantrl/agents/AgentPPO.py:27-30](elegantrl/agents/AgentPPO.py:27-30), [elegantrl/agents/AgentTD3.py:22-25](elegantrl/agents/AgentTD3.py:22-25)

## Configuration for Multi-GPU Training

The configuration system supports distributed training across multiple GPUs:

```python
# Configure multi-GPU training
args.learner_gpu_ids = (0, 1, 2, 3)  # Use GPUs 0-3
args.num_workers = 4  # 4 worker processes per GPU

# Start multi-GPU training
train_agent(args)  # Will automatically use multi-GPU mode
```

This leverages the `learner_gpu_ids` parameter to distribute the training workload across multiple GPUs, with each GPU handling multiple workers.

Sources: [elegantrl/train/run.py:164-202](elegantrl/train/run.py:164-202)

## Logging and Debugging

The configuration system provides a `print_config()` method to display all parameters in a readable format, which is useful for debugging and ensuring that the experiment uses the intended settings:

```python
args.print_config()  # Prints all configuration parameters
```

This prints all configuration parameters, making it easier to verify and record experiment settings.

Sources: [elegantrl/train/config.py:113-115](elegantrl/train/config.py:113-115)

## Summary

The Configuration System in ElegantRL provides a centralized, flexible, and extensible way to configure reinforcement learning experiments. It handles parameters for agents, environments, training processes, hardware allocation, and evaluation, making it easy to customize experiments while maintaining good defaults. The system supports both single-GPU and multi-GPU training, as well as various algorithms with their specific hyperparameters.

---

# Page: Replay Buffer

# Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/agents/AgentBase.py](elegantrl/agents/AgentBase.py)
- [elegantrl/agents/AgentDQN.py](elegantrl/agents/AgentDQN.py)
- [elegantrl/agents/AgentEmbedDQN.py](elegantrl/agents/AgentEmbedDQN.py)
- [elegantrl/agents/AgentPPO.py](elegantrl/agents/AgentPPO.py)
- [elegantrl/agents/AgentSAC.py](elegantrl/agents/AgentSAC.py)
- [elegantrl/agents/AgentTD3.py](elegantrl/agents/AgentTD3.py)
- [elegantrl/train/config.py](elegantrl/train/config.py)
- [elegantrl/train/evaluator.py](elegantrl/train/evaluator.py)
- [elegantrl/train/replay_buffer.py](elegantrl/train/replay_buffer.py)
- [elegantrl/train/run.py](elegantrl/train/run.py)
- [examples/demo_A2C_PPO_discrete.py](examples/demo_A2C_PPO_discrete.py)

</details>



The Replay Buffer system is a critical component in ElegantRL that stores and manages transitions (state, action, reward, etc.) from agent-environment interactions. It's primarily used in off-policy reinforcement learning algorithms such as DQN, DDPG, TD3, and SAC to break temporal correlations in sequential data, reuse past experiences, and stabilize training.

This document explains the implementation, functionality, and integration of the replay buffer within the ElegantRL framework. For information about the wider training system architecture, see [Training System](#4).

## Architecture and Integration

The replay buffer serves as a data storage and sampling mechanism between the agent and training loops. The diagram below illustrates how the replay buffer fits into ElegantRL's architecture:

```mermaid
graph TD
    subgraph "Training Loop"
        direction TB
        Agent["AgentBase"] <-->|"explore_env()"| Environment["Environment"]
        Agent -->|"stores transitions via\nbuffer.update()"| ReplayBuffer["ReplayBuffer"]
        ReplayBuffer -->|"returns random batches via\nbuffer.sample()"| Agent
        Agent -->|"updates policy via\nupdate_net(buffer)"| Agent
    end

    subgraph "Agent Interface"
        UpdateNet["update_net()"] --> UpdateObjectives["update_objectives()"]
    end

    Config -->|"initializes"| ReplayBuffer
    ReplayBuffer -.->|"used in"| UpdateNet
```

Sources: [elegantrl/train/replay_buffer.py:11-67](). [elegantrl/agents/AgentBase.py:172-224](). [elegantrl/train/run.py:63-76]().

## Core Components

The `ReplayBuffer` class stores transitions and provides sampling capabilities. It contains these key components:

```mermaid
classDiagram
    class ReplayBuffer {
        +int max_size
        +int num_seqs
        +int p (pointer)
        +bool if_full
        +int cur_size
        +Tensor states
        +Tensor actions
        +Tensor rewards
        +Tensor undones
        +Tensor unmasks
        +bool if_use_per
        +SumTree[] sum_trees
        +update()
        +sample()
        +sample_for_per()
        +td_error_update_for_per()
        +save_or_load_history()
        +update_cum_rewards()
    }
    
    class SumTree {
        +int buf_len
        +int max_len
        +int depth
        +Tensor tree
        +update_id()
        +update_ids()
        +get_leaf_id_and_value()
        +important_sampling()
    }
    
    ReplayBuffer --> SumTree : uses when if_use_per=True
```

Sources: [elegantrl/train/replay_buffer.py:11-224](). [elegantrl/train/replay_buffer.py:226-299]().

## Buffer Structure and Memory Layout

The replay buffer maintains a circular buffer of fixed size with multiple data tensors. Understanding the memory layout is important for grasping how transitions are stored and retrieved:

```mermaid
graph TD
    subgraph "ReplayBuffer Memory Layout"
        StatesMemory["states[max_size, num_seqs, state_dim]"]
        ActionsMemory["actions[max_size, num_seqs, action_dim]"]
        RewardsMemory["rewards[max_size, num_seqs]"]
        UndonesMemory["undones[max_size, num_seqs]"]
        UnmasksMemory["unmasks[max_size, num_seqs]"]
    end
    
    subgraph "Memory Organization"
        direction TB
        BufferHead["Pointer (p)"] -->|"points to next write position"| CircularBuffer["Circular Buffer Structure"]
        CircularMemory["Memory when full:\nOldest data gets overwritten first"]
    end
```

The buffer structure has:
- `max_size`: Maximum number of timesteps that can be stored
- `num_seqs`: Number of parallel sequences (environments × workers)
- `p`: Pointer indicating next position to write
- `if_full`: Flag indicating if buffer has reached capacity
- `cur_size`: Current number of timesteps stored

Sources: [elegantrl/train/replay_buffer.py:20-61](). [elegantrl/train/replay_buffer.py:78-118]().

## Initialization

The replay buffer is initialized during the training setup process:

```mermaid
sequenceDiagram
    participant Train as train_agent
    participant Config as args:Config
    participant Buffer as ReplayBuffer
    
    Train->>Config: init_before_training()
    Train->>Buffer: Create ReplayBuffer(gpu_id, num_seqs, max_size, state_dim, action_dim, if_use_per, ...)
    Note over Buffer: Allocate memory on specified device (CPU/GPU)
    Note over Buffer: Initialize tensors for states, actions, rewards, etc.
    Note over Buffer: Setup PER if requested (if_use_per=True)
```

Sources: [elegantrl/train/run.py:63-76](). [elegantrl/train/replay_buffer.py:11-76](). [elegantrl/train/run.py:241-255]().

## Updating Buffer with New Experiences

The `update` method adds new transitions to the buffer, handling the case when the buffer fills up:

```mermaid
flowchart TD
    Start["update(items)"] --> Extract["Extract states, actions, rewards,\nundones, unmasks from items"]
    Extract --> CheckFull{"p + add_size > max_size?"}
    
    CheckFull -->|"Yes"| SetFull["Set if_full = True"]
    SetFull --> SplitData["Split data into two parts:\n1. From p to max_size\n2. From 0 to overflow"]
    SplitData --> StoreWrapped["Store in wrapped manner"]
    
    CheckFull -->|"No"| StoreSequential["Store sequentially\nfrom p to p+add_size"]
    
    StoreWrapped --> UpdatePER{"if_use_per?"}
    StoreSequential --> UpdatePER
    
    UpdatePER -->|"Yes"| StorePriorities["Update sum trees\nwith new priorities"]
    UpdatePER -->|"No"| Skip["Skip PER update"]
    
    StorePriorities --> UpdatePointer["Update pointer\nand current size"]
    Skip --> UpdatePointer
    
    UpdatePointer --> End["End"]
```

Sources: [elegantrl/train/replay_buffer.py:78-118]().

## Sampling Transitions for Learning

The buffer provides two sampling methods:

1. **Regular Sampling** via `sample()` method: Returns random batches for training
2. **Prioritized Sampling** via `sample_for_per()` method: Samples based on TD error priorities

```mermaid
graph TD
    subgraph "Regular Sampling"
        Sample["sample(batch_size)"] --> GenerateIDs["Generate random indices"]
        GenerateIDs --> FlattenIDs["Calculate flattened indices\n(ids0, ids1)"]
        FlattenIDs --> ReturnBatch["Return batch of transitions"]
    end
    
    subgraph "Prioritized Sampling (PER)"
        SamplePER["sample_for_per(batch_size)"] --> GenerateWeighted["Generate weighted indices\nbased on priorities"]
        GenerateWeighted --> CalculateBeta["Calculate importance sampling weights"]
        CalculateBeta --> ReturnWeightedBatch["Return batch with importance weights"]
    end
```

The sampling methods return tuples containing:
- Current states
- Actions
- Rewards
- Undone flags (inverted terminal flags)
- Unmask flags (inverted truncation flags)
- Next states

With PER, it additionally returns importance weights and indices for priority updates.

Sources: [elegantrl/train/replay_buffer.py:120-166](). [elegantrl/agents/AgentBase.py:191-200]().

## Prioritized Experience Replay (PER)

When `if_use_per=True`, the buffer uses a sum-tree data structure to efficiently sample transitions based on their TD errors:

```mermaid
graph TD
    subgraph "PER Components"
        SumTrees["Multiple SumTrees (one per sequence)"]
        Alpha["Alpha parameter (prioritization factor)"]
        Beta["Beta parameter (importance sampling)"]
    end
    
    subgraph "PER Workflow"
        Store["Store transition"] --> InitPriority["Assign initial high priority"]
        Sample["Sample transition"] --> WeightedSample["Sample based on priority"]
        WeightedSample --> CorrectBias["Apply importance sampling\nto correct bias"]
        Update["Update network"] --> CalculateTDError["Calculate TD error"]
        CalculateTDError --> UpdatePriority["Update transition priority\nbased on TD error"]
    end
```

Key PER methods:
- `td_error_update_for_per()`: Updates transition priorities based on TD errors
- `important_sampling()` in `SumTree`: Samples transitions with probability proportional to their priority

Sources: [elegantrl/train/replay_buffer.py:63-76](). [elegantrl/train/replay_buffer.py:168-179](). [elegantrl/train/replay_buffer.py:226-299]().

## Integration with Agents

The replay buffer is used by agents in their training loops. The typical interaction pattern is:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Buffer as ReplayBuffer
    participant Environment as Environment
    
    Agent->>Environment: explore_env(env, horizon_len)
    Environment-->>Agent: Return transitions (states, actions, rewards, etc.)
    Agent->>Buffer: buffer.update(buffer_items)
    
    loop For update_times iterations
        Agent->>Buffer: buffer.sample(batch_size) or buffer.sample_for_per(batch_size)
        Buffer-->>Agent: Return batch of transitions
        Agent->>Agent: update_objectives(buffer, update_t)
        Note over Agent: Update networks based on sampled batch
    end
```

For off-policy agents, the buffer enables multiple updates from a single batch of collected experiences.

Sources: [elegantrl/agents/AgentBase.py:172-224](). [elegantrl/train/run.py:102-126]().

## Persistence and Recovery

The replay buffer provides functionality to save and load its state for continued training:

```mermaid
graph TD
    subgraph "Save Buffer"
        SaveBuffer["save_or_load_history(cwd, if_save=True)"] --> SaveStates["Save states tensor"]
        SaveStates --> SaveActions["Save actions tensor"]
        SaveActions --> SaveRewards["Save rewards tensor"]
        SaveRewards --> SaveUndones["Save undones tensor"]
    end
    
    subgraph "Load Buffer"
        LoadBuffer["save_or_load_history(cwd, if_save=False)"] --> CheckFiles["Check if all files exist"]
        CheckFiles --> LoadStates["Load states tensor"]
        LoadStates --> LoadActions["Load actions tensor"]
        LoadActions --> LoadRewards["Load rewards tensor"]
        LoadRewards --> LoadUndones["Load undones tensor"]
        LoadUndones --> RestorePointers["Restore pointer and size information"]
    end
```

This functionality is typically used when:
- Saving training checkpoints
- Continuing training from a previous run
- Sharing replay buffer data across different training runs

Sources: [elegantrl/train/replay_buffer.py:181-211](). [elegantrl/train/run.py:137-138]().

## Advanced Feature: Cumulative Rewards

The buffer can update cumulative rewards, which some algorithms use to enhance training:

```python
def update_cum_rewards(self, get_cumulative_rewards):
    # Calculate cumulative rewards for recent transitions
    cum_rewards = get_cumulative_rewards(rewards=self.rewards[p0:p1, :],
                                        undones=self.undones[p0:p1, :])
    self.cum_rewards[p0:p1, :] = cum_rewards
```

This feature is controlled by the `lambda_fit_cum_r` parameter in agent configurations and helps agents better fit the value function to cumulative returns.

Sources: [elegantrl/train/replay_buffer.py:213-223](). [elegantrl/agents/AgentBase.py:176-177]().

## Usage Across Different Training Modes

The replay buffer operates differently in different training modes:

1. **Single-Process Mode**: A single buffer is created and used directly
2. **Multi-Processing Mode**: Buffer is created in the Learner process, and workers send experiences to it
3. **Multi-GPU Mode**: Multiple buffers are created, one per GPU, with data sharing between them

```mermaid
graph TD
    subgraph "Single Process"
        SingleAgent["Agent"] <--> SingleBuffer["ReplayBuffer"]
    end
    
    subgraph "Multi-Processing"
        Workers["Worker Processes"] -->|"Send experiences"| LearnerProcess["Learner Process"]
        LearnerProcess -->|"Updates"| LearnerBuffer["ReplayBuffer"]
        LearnerBuffer -->|"Provides samples"| LearnerProcess
    end
    
    subgraph "Multi-GPU"
        GPU1["GPU 1 Learner"] <-->|"Share data"| GPU2["GPU 2 Learner"]
        GPU1 <--> Buffer1["ReplayBuffer 1"]
        GPU2 <--> Buffer2["ReplayBuffer 2"]
    end
```

Sources: [elegantrl/train/run.py:39-138](). [elegantrl/train/run.py:141-358](). [elegantrl/train/run.py:165-211]().

## Conclusion

The replay buffer is a fundamental component of ElegantRL's off-policy reinforcement learning implementation. It provides efficient storage and sampling of transitions, supports prioritized experience replay, and integrates seamlessly with different agent types and training configurations.

Understanding the replay buffer is essential for comprehending how off-policy algorithms operate in ElegantRL, as it forms the bridge between environment interaction and network updates in the learning process.

---

# Page: Parallel Training

# Parallel Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)
- [elegantrl/__init__.py](elegantrl/__init__.py)

</details>



## Purpose and Scope

This document explains the parallel training capabilities in ElegantRL, which enable accelerated reinforcement learning through distributed computation. ElegantRL supports multiple types of parallelism to improve training efficiency, including worker parallelism, learner parallelism, and multi-GPU training. This page focuses specifically on the implementation and usage of these parallel training methods.

For information about the general training process, see [Training System](#4). For details about environment parallelism using vectorized environments, see [Vectorized Environments](#5.3).

## Parallel Training Architecture

ElegantRL implements parallel training through several specialized functions that handle different forms of parallelism. The library follows a modular design where the core training logic is extended with parallel processing capabilities.

```mermaid
graph TD
    subgraph "Parallel Training System"
        train_agent["train_agent()"] --> single["train_agent_single_process()"]
        train_agent --> mp["train_agent_multiprocessing()"]
        train_agent --> mp_multi_gpu["train_agent_multiprocessing_multi_gpu()"]
        
        mp --> Learner["Learner Process"]
        mp --> Workers["Worker Processes (1..N)"]
        
        mp_multi_gpu --> GPU1["GPU 1 Process"]
        mp_multi_gpu --> GPU2["GPU 2 Process"]
        mp_multi_gpu --> GPUN["GPU N Process..."]
        
        subgraph "Worker-Learner Architecture"
            Workers -->|"Generate experiences"| Buffer["Shared Replay Buffer"]
            Buffer -->|"Sample batches"| Learner
            Learner -->|"Update network"| Network["Agent Networks"]
            Network -->|"Sync parameters"| Workers
        end
    end
```

Sources: [elegantrl/__init__.py:1-8]()

## Types of Parallelism

ElegantRL supports three main forms of parallelism for training reinforcement learning agents:

| Parallelism Type | Function | Description | Main Benefit |
|------------------|----------|-------------|--------------|
| Single-Process | `train_agent_single_process` | Basic training with no parallelism | Simplicity |
| Multi-Process | `train_agent_multiprocessing` | Separates environment interaction (workers) from learning (learner) | Improved CPU utilization |
| Multi-GPU | `train_agent_multiprocessing_multi_gpu` | Distributes training across multiple GPUs | Linear speedup with GPU count |
| Tournament-based | `train_and_evaluate_mp` (with `args.learner_gpus` as list of lists) | Runs multiple agents in parallel with tournament selection | Ensemble performance |

Sources: [elegantrl/__init__.py:1-8](), [docs/source/tutorial/BipedalWalker-v3.rst:97-129]()

## Worker-Learner Parallelism

In the multi-process setting, ElegantRL separates the training process into worker processes and a learner process. This architecture is ideal for maximizing CPU and GPU utilization, where CPU-bound tasks (environment interaction) and GPU-bound tasks (network updates) can happen concurrently.

```mermaid
sequenceDiagram
    participant Worker1 as "Worker Process 1"
    participant Worker2 as "Worker Process 2"
    participant Buffer as "Shared Replay Buffer"
    participant Learner as "Learner Process"
    
    Note over Worker1, Worker2: Multiple workers interact with environments
    Worker1->>Buffer: Store experiences
    Worker2->>Buffer: Store experiences
    loop Learning Loop
        Learner->>Buffer: Sample batches
        Learner->>Learner: Update network parameters
    end
    Learner->>Worker1: Sync updated parameters
    Learner->>Worker2: Sync updated parameters
    
    Note over Worker1, Worker2, Learner: Continue until convergence
```

Sources: [docs/source/tutorial/redq.rst](), [docs/source/tutorial/BipedalWalker-v3.rst:97-129]()

## Multi-GPU Training

ElegantRL implements multi-GPU training by distributing the training across multiple GPUs, with each GPU handling a separate agent. The implementation allows for linear speedup with the number of GPUs and is particularly effective for large-scale training.

```mermaid
graph TD
    subgraph "Multi-GPU Training"
        subgraph "GPU 0"
            Agent0["Agent Instance"]
            Buffer0["Replay Buffer"]
            Env0["Environment Instances"]
            
            Agent0 -->|"interact"| Env0
            Env0 -->|"experiences"| Buffer0
            Buffer0 -->|"sample batches"| Agent0
        end
        
        subgraph "GPU 1"
            Agent1["Agent Instance"]
            Buffer1["Replay Buffer"]
            Env1["Environment Instances"]
            
            Agent1 -->|"interact"| Env1
            Env1 -->|"experiences"| Buffer1
            Buffer1 -->|"sample batches"| Agent1
        end
        
        subgraph "GPU 2"
            Agent2["Agent Instance"]
            Buffer2["Replay Buffer"]
            Env2["Environment Instances"]
            
            Agent2 -->|"interact"| Env2
            Env2 -->|"experiences"| Buffer2
            Buffer2 -->|"sample batches"| Agent2
        end
        
        Orchestrator["Parameter Orchestrator"]
        
        Agent0 <-->|"parameter sync"| Orchestrator
        Agent1 <-->|"parameter sync"| Orchestrator
        Agent2 <-->|"parameter sync"| Orchestrator
    end
```

Sources: [docs/source/tutorial/BipedalWalker-v3.rst:97-129]()

## Tournament-based Ensemble Training

ElegantRL supports tournament-based ensemble training, an advanced form of parallel training that uses multiple GPU instances to train a pool of agents and maintains a leaderboard of the best-performing ones.

```mermaid
graph TD
    subgraph "Tournament-based Ensemble Training"
        TrainingPool["Training Pool"]
        Leaderboard["Leaderboard"]
        Orchestrator["Orchestrator"]
        Generator["Generator"]
        Updater["Updater"]
        
        Orchestrator -->|"1. Instantiate agent"| TrainingPool
        Generator -->|"2. Initialize from leaderboard"| TrainingPool
        TrainingPool -->|"3. Train agent"| Updater
        Updater -->|"4. Update if performance improved"| Leaderboard
        Leaderboard -->|"Provide best agents"| Generator
    end
```

Sources: [docs/source/tutorial/elegantrl-podracer.rst:10-37]()

## Using Parallel Training

To use the parallel training capabilities in ElegantRL, you need to configure the `arguments` object appropriately and call the corresponding training function.

### Single-Process Training

For simple experiments or debugging:

```python
args.learner_gpus = 0  # Use GPU 0
train_and_evaluate(args)
```

### Multi-Process Training

For improved CPU utilization with worker-learner separation:

```python
args.learner_gpus = 0  # Use GPU 0
train_and_evaluate_mp(args)
```

### Multi-GPU Training

For distributed training across multiple GPUs:

```python
args.learner_gpus = [0, 1, 2, 3]  # Use GPUs 0, 1, 2, 3
train_and_evaluate_mp(args)
```

### Tournament-based Ensemble Training

For advanced ensemble training with a population of agents:

```python
args.learner_gpus = [[i, ] for i in range(4)]  # [[0,], [1, ], [2, ], [3, ]]
python_path = '.../bin/python3'  # Path to Python interpreter
train_and_evaluate_mp(args, python_path)
```

Sources: [docs/source/tutorial/BipedalWalker-v3.rst:97-129]()

## GPU-Accelerated Environments with Isaac Gym

ElegantRL supports worker parallelism through GPU-accelerated environments such as NVIDIA Isaac Gym, which can simulate thousands of environments in parallel on a single GPU. This is particularly effective for robotics tasks that require high-performance physics simulation.

```mermaid
graph TD
    subgraph "Isaac Gym Integration"
        subgraph "GPU"
            IsaacSimulation["Isaac Gym Simulation"]
            
            Env1["Environment 1"]
            Env2["Environment 2"]
            EnvN["Environment N (thousands)"]
            
            IsaacSimulation --> Env1
            IsaacSimulation --> Env2
            IsaacSimulation --> EnvN
        end
        
        Agent["ElegantRL Agent"]
        
        Agent -->|"Batch actions"| IsaacSimulation
        IsaacSimulation -->|"Batch observations, rewards"| Agent
    end
```

To use Isaac Gym with ElegantRL:

```python
from elegantrl.envs.IsaacGym import IsaacVecEnv, IsaacOneEnv

env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,  # Simulate 4096 environments in parallel
    'env_name': 'Ant',
    # Other environment parameters...
}

args = Arguments(agent=AgentPPO, env_func=env_func, env_args=env_args)
args.worker_num = 1  # With Isaac Gym, we use 1 worker that handles all environments
args.learner_gpus = 0  # Use GPU 0
train_and_evaluate_mp(args)
```

Sources: [docs/source/tutorial/isaacgym.rst:57-111]()

## Performance Considerations

When using parallel training in ElegantRL, consider the following factors:

1. **Worker-to-GPU Ratio**: For multi-process training, finding the optimal number of worker processes per GPU is crucial for performance.

2. **Environment Complexity**: For simpler environments, the overhead of parallelism might outweigh the benefits, while complex environments can benefit greatly from parallelism.

3. **Memory Requirements**: Multi-GPU training distributes memory usage across GPUs, allowing for larger models and buffer sizes.

4. **Network Architecture**: Different network architectures may benefit differently from parallelism, so experimentation is recommended.

5. **Batch Size**: Larger batch sizes often work better with parallel training, as they amortize the communication overhead.

Sources: [docs/source/tutorial/isaacgym.rst:34-56](), [docs/source/tutorial/elegantrl-podracer.rst:41-67]()

## Scaling Example: Stock Trading

As demonstrated in the ElegantRL-Podracer tutorial, parallel training can achieve significant speedups for real-world applications like stock trading. Tournament-based ensemble training with 80 GPUs can reduce training time by more than 50% compared to using 16 GPUs, while achieving better performance.

| Configuration | Time to Reach 1.7 Return | Time to Reach 1.8 Return |
|---------------|--------------------------|--------------------------|
| 80 GPUs       | 1900s                    | 2200s                    |
| 32 GPUs       | 2400s                    | 2800s                    |
| 16 GPUs       | 3400s                    | 4000s                    |

Sources: [docs/source/tutorial/elegantrl-podracer.rst:41-67]()

In conclusion, ElegantRL's parallel training capabilities provide a flexible and scalable framework for accelerating reinforcement learning across a wide range of applications. By separating workers and learners, leveraging multiple GPUs, and supporting tournament-based evolution, ElegantRL can efficiently utilize available hardware resources to improve training speed and performance.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/agent.rst](docs/source/helloworld/agent.rst)
- [docs/source/helloworld/env.rst](docs/source/helloworld/env.rst)
- [docs/source/helloworld/net.rst](docs/source/helloworld/net.rst)
- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)

</details>



This page documents the environment system in ElegantRL, which provides a standardized interface for reinforcement learning environments and includes support for various environment types, from standard Gym/Gymnasium environments to high-performance vectorized environments for parallel simulation. For information about training with these environments, see [Training System](#4).

## Environment System Overview

The environment system in ElegantRL provides a consistent interface for different types of environments while enabling high-performance parallel simulation through GPU acceleration. This system is designed to support both standard single-process environments and massively parallel vectorized environments.

```mermaid
graph TD
    EnvSystem["Environment System"] -->|"wraps"| StandardEnv["Standard Environments\nGym/Gymnasium"]
    EnvSystem -->|"wraps"| VectorizedEnv["Vectorized Environments\nCUDA-accelerated"]
    EnvSystem -->|"wraps"| ThirdPartyEnv["Third-Party Environments\nIsaac Gym"]
    
    EnvSystem -->|"provides"| EnvFunctions["Utility Functions"]
    EnvFunctions -->|"function"| GetGymEnvArgs["get_gym_env_args()"]
    EnvFunctions -->|"function"| BuildEnv["build_env()"]
    
    EnvSystem -->|"standardizes"| EnvInterface["Environment Interface"]
    EnvInterface -->|"method"| Reset["reset()"]
    EnvInterface -->|"method"| Step["step(action)"]
    
    TrainSystem["Training System"] -->|"uses"| EnvSystem
    Agent["Agent"] -->|"interacts with"| EnvSystem
```

Sources: `docs/source/helloworld/env.rst`, `docs/source/tutorial/isaacgym.rst`, `docs/source/tutorial/Creating_VecEnv.rst`

## Environment Integration in Training Process

Environments in ElegantRL are integrated into the training process through a standardized interface. During training, the environment receives actions from the agent, executes them, and returns the next state, reward, and done signal to the agent.

```mermaid
sequenceDiagram
    participant Agent as "AgentBase"
    participant Env as "Environment"
    participant Buffer as "ReplayBuffer"
    
    Note over Env: Initialized with env_func and env_args
    
    Agent->>Env: choose_action(state)
    Env->>Env: step(action)
    Env->>Agent: next_state, reward, done, info
    Agent->>Buffer: store_transition(state, action, reward, next_state, done)
    Agent->>Agent: update_net()
    
    alt done is True
        Env->>Env: reset()
    end
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst`, `docs/source/tutorial/LunarLanderContinuous-v2.rst`

## Supported Environment Types

### Standard Gym/Gymnasium Environments

ElegantRL seamlessly integrates with standard OpenAI Gym/Gymnasium environments such as BipedalWalker-v3 and LunarLanderContinuous-v2. These environments are created using the `gym.make()` function.

Example environment configuration for BipedalWalker-v3:

```python
env_func = gym.make
env_args = {
    'env_num': 1,
    'env_name': 'BipedalWalker-v3',
    'max_step': 1600,
    'state_dim': 24,
    'action_dim': 4,
    'if_discrete': False,
    'target_return': 300,
    'id': 'BipedalWalker-v3',
}
```

The `get_gym_env_args()` function is used to extract these parameters from a Gym environment:

```python
get_gym_env_args(gym.make('BipedalWalker-v3'), if_print=True)
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:36-54`, `docs/source/tutorial/LunarLanderContinuous-v2.rst:34-55`

### Vectorized Environments (VecEnv)

Vectorized environments enable parallel simulation by processing multiple environment instances simultaneously. ElegantRL supports creating custom vectorized environments for GPU acceleration, which significantly improves training throughput.

```mermaid
graph TD
    VecEnv["VecEnv"] -->|"contains"| Env1["Environment 1"]
    VecEnv -->|"contains"| Env2["Environment 2"]
    VecEnv -->|"contains"| Env3["Environment 3"]
    VecEnv -->|"contains"| EnvN["Environment N"]
    
    Agent["AgentBase"] -->|"actions[env_num, action_dim]"| VecEnv
    VecEnv -->|"states[env_num, state_dim], rewards[env_num], dones[env_num]"| Agent
    
    TorchTensor["torch.Tensor"] -->|"enables"| ParallelComputation["Parallel Computation"]
    ParallelComputation -->|"accelerates"| VecEnv
    
    VecEnv -->|"method"| Reset["reset() → states"]
    VecEnv -->|"method"| Step["step(actions) → states, rewards, dones, info"]
    VecEnv -->|"property"| EnvNum["env_num"]
    VecEnv -->|"property"| Device["device (CUDA tensor location)"]
```

A key example is the `ChasingVecEnv` environment, which demonstrates the implementation of a GPU-accelerated vectorized environment:

```python
class ChasingVecEnv:
    def __init__(self, dim=2, env_num=4096, device_id=0):
        self.env_num = env_num
        self.device = torch.device(f"cuda:{device_id}")
        # Initialize environment state using torch tensors
        
    def reset(self):
        # Reset all environments in parallel
        return self.get_state()
        
    def step(self, actions):
        # Process batch of actions in parallel
        # Update environment state using tensor operations
        # Calculate rewards and done flags
        return next_states, rewards, dones, info
```

Sources: `docs/source/tutorial/Creating_VecEnv.rst:10-112`

### NVIDIA Isaac Gym Integration

ElegantRL integrates with NVIDIA Isaac Gym, a high-performance physics simulation environment for reinforcement learning research. Isaac Gym enables thousands of environments to run in parallel on a single GPU, achieving orders of magnitude faster training.

ElegantRL provides wrappers `IsaacVecEnv` and `IsaacOneEnv` to interface with Isaac Gym:

```python
env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,
    'env_name': 'Ant',
    'max_step': 1000,
    'state_dim': 60,
    'action_dim': 8,
    'if_discrete': False,
    'target_return': 14000.0,
    'device_id': None,  # set by worker
    'if_print': False,
}
```

The `IsaacVecEnv` wrapper enables massively parallel simulation for training, while `IsaacOneEnv` is used for evaluation purposes:

```python
args.eval_env_func = IsaacOneEnv
args.eval_env_args = args.env_args.copy()
args.eval_env_args['env_num'] = 1
```

Sources: `docs/source/tutorial/isaacgym.rst:9-80`, `docs/source/tutorial/elegantrl-podracer.rst:71-119`

## Environment Configuration

Environment configuration in ElegantRL typically involves specifying an environment creation function (`env_func`) and a dictionary of environment parameters (`env_args`). These are passed to the `Arguments` class during initialization:

```mermaid
graph TD
    Arguments["Arguments Class"] -->|"initializes with"| EnvFunc["env_func\n(Environment Creation Function)"]
    Arguments -->|"initializes with"| EnvArgs["env_args\n(Environment Parameters Dictionary)"]
    
    EnvArgs -->|"parameter"| EnvNum["env_num\n(Number of environments)"]
    EnvArgs -->|"parameter"| EnvName["env_name\n(Environment name)"]
    EnvArgs -->|"parameter"| MaxStep["max_step\n(Maximum steps per episode)"]
    EnvArgs -->|"parameter"| StateDim["state_dim\n(State dimension)"]
    EnvArgs -->|"parameter"| ActionDim["action_dim\n(Action dimension)"]
    EnvArgs -->|"parameter"| IfDiscrete["if_discrete\n(Is action space discrete?)"]
    EnvArgs -->|"parameter"| TargetReturn["target_return\n(Target performance)"]
    EnvArgs -->|"parameter"| DeviceID["device_id\n(GPU ID for vectorized envs)"]
```

Common environment parameters include:

| Parameter | Description |
|-----------|-------------|
| `env_num` | Number of environments (1 for standard, many for vectorized) |
| `env_name` | Name of the environment |
| `max_step` | Maximum steps per episode |
| `state_dim` | Dimension of the state space |
| `action_dim` | Dimension of the action space |
| `if_discrete` | Boolean indicating if the action space is discrete |
| `target_return` | Target return to achieve |
| `device_id` | GPU device ID (for vectorized environments) |

Example configuration:

```python
args = Arguments(AgentPPO, env_func=env_func, env_args=env_args)
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:56-79`, `docs/source/tutorial/LunarLanderContinuous-v2.rst:58-81`, `docs/source/tutorial/isaacgym.rst:63-80`

## Scaling Environments for Parallel Training

ElegantRL supports various levels of environment parallelism to accelerate training:

1. **Single-process training**: Uses one environment instance
2. **Multi-process training**: Distributes environment interaction across multiple worker processes
3. **GPU-accelerated vectorized environments**: Simulates thousands of environments in parallel on a single GPU
4. **Multi-GPU training**: Distributes vectorized environments across multiple GPUs

```mermaid
graph TD
    ParallelTraining["Parallel Training Approaches"] -->|"approach"| SingleProcess["Single-Process Training\n(One environment)"]
    ParallelTraining -->|"approach"| MultiProcess["Multi-Process Training\n(Multiple worker processes)"]
    ParallelTraining -->|"approach"| VectorizedEnv["GPU-Accelerated VecEnv\n(Thousands of environments)"]
    ParallelTraining -->|"approach"| MultiGPU["Multi-GPU Training\n(Multiple VecEnvs across GPUs)"]
    
    VectorizedEnv -->|"implementation"| IsaacGym["IsaacVecEnv\n(4096+ parallel environments)"]
    VectorizedEnv -->|"implementation"| CustomVecEnv["Custom VecEnv\n(ChasingVecEnv)"]
    
    ElegantRLPodracer["Tournament-based Ensemble Training"] -->|"utilizes"| MultiGPU
```

For vectorized environments, choosing the appropriate `env_num` is critical for performance. Higher values (e.g., 4096 for Isaac Gym) can dramatically accelerate training by leveraging GPU parallelism.

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:93-129`, `docs/source/tutorial/isaacgym.rst:34-55`, `docs/source/tutorial/elegantrl-podracer.rst:10-41`

## Summary

The environment system in ElegantRL provides a flexible and high-performance framework for reinforcement learning environments. It supports standard Gym/Gymnasium environments, custom vectorized environments, and integration with third-party systems like NVIDIA Isaac Gym. This design enables efficient utilization of computational resources, from single-process training to massively parallel simulation on multiple GPUs.

The environment system is tightly integrated with the training system, allowing for seamless experimentation across different environments and training configurations. By leveraging GPU acceleration for vectorized environments, ElegantRL can achieve orders of magnitude faster training compared to traditional approaches.

Sources: All referenced files

---

# Page: OpenAI Gym Integration

# OpenAI Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/agent.rst](docs/source/helloworld/agent.rst)
- [docs/source/helloworld/env.rst](docs/source/helloworld/env.rst)
- [docs/source/helloworld/net.rst](docs/source/helloworld/net.rst)
- [examples/tutorial_Hopper-v3.py](examples/tutorial_Hopper-v3.py)
- [examples/tutorial_LunarLanderContinous-v2.py](examples/tutorial_LunarLanderContinous-v2.py)
- [tutorial_BipedalWalker_v3.ipynb](tutorial_BipedalWalker_v3.ipynb)
- [tutorial_LunarLanderContinuous_v2.ipynb](tutorial_LunarLanderContinuous_v2.ipynb)

</details>



This page documents how ElegantRL integrates with OpenAI Gym (and its successor, Gymnasium) environments for reinforcement learning. It covers the interface mechanisms, environment setup, and usage patterns. For information about NVIDIA Isaac Gym integration, see [Isaac Gym Integration](#5.2).

## Overview

ElegantRL provides a seamless interface to standard OpenAI Gym environments, allowing researchers and practitioners to focus on algorithm development rather than environment logistics. The integration supports both discrete and continuous action spaces, handles environment information extraction, and manages the interaction between agents and environments during training.

```mermaid
flowchart TD
    subgraph "ElegantRL"
        Config["Config/Arguments"] 
        Agent["Agent Classes"]
        TrainingSystem["Training System"]
    end
    
    subgraph "Integration Layer"
        EnvWrapper["Environment Wrapper"]
        EnvArgs["get_gym_env_args()"]
        BuildEnv["build_env()"]
    end
    
    subgraph "OpenAI Gym"
        GymEnv["gym.make()"]
        ObsSpace["Observation Space"]
        ActionSpace["Action Space"]
        StepFunc["step()"]
        ResetFunc["reset()"]
    end
    
    Config --> EnvWrapper
    EnvArgs --> Config
    BuildEnv --> EnvWrapper
    GymEnv --> BuildEnv
    EnvWrapper --> TrainingSystem
    Agent --> TrainingSystem
    
    ObsSpace --> EnvArgs
    ActionSpace --> EnvArgs
    EnvWrapper --> StepFunc
    EnvWrapper --> ResetFunc
```

Sources: 
- [examples/tutorial_Hopper-v3.py]()
- [examples/tutorial_LunarLanderContinous-v2.py]()
- [tutorial_LunarLanderContinuous_v2.ipynb]()
- [tutorial_BipedalWalker_v3.ipynb]()

## Environment Information Extraction

ElegantRL uses the `get_gym_env_args` function to extract necessary information from any Gym environment. This function inspects the observation and action spaces to determine dimensions, types, and other properties needed for agent configuration.

```mermaid
flowchart LR
    subgraph "get_gym_env_args()"
        Extract["Extract Environment\nInformation"]
        CheckDiscrete["Check if\nDiscrete Actions"]
        DetermineStateDim["Determine\nState Dimensions"]
        DetermineActionDim["Determine\nAction Dimensions"]
        SetMaxStep["Set Maximum\nSteps per Episode"]
    end
    
    GymEnv["gym.Env"] --> Extract
    Extract --> CheckDiscrete
    Extract --> DetermineStateDim
    Extract --> DetermineActionDim
    Extract --> SetMaxStep
    
    CheckDiscrete & DetermineStateDim & DetermineActionDim & SetMaxStep --> EnvArgs["Environment Arguments\nDictionary"]
```

Example usage of `get_gym_env_args`:

```python
env = gym.make("LunarLanderContinuous-v2")
env_args = get_gym_env_args(env, if_print=False)
```

Which produces:

```
{
    'env_name': 'LunarLanderContinuous-v2',
    'num_envs': 1,
    'max_step': 1000,
    'state_dim': 8,
    'action_dim': 2,
    'if_discrete': False
}
```

Sources:
- [examples/tutorial_Hopper-v3.py:10-11]()
- [examples/tutorial_LunarLanderContinous-v2.py:8]()
- [tutorial_LunarLanderContinuous_v2.ipynb:167]()
- [tutorial_BipedalWalker_v3.ipynb:129]()
- [docs/source/helloworld/env.rst:4]()

## Environment Setup

The environment setup process involves creating a Gym environment using the standard `gym.make` function and configuring it with the appropriate parameters. ElegantRL provides a `build_env` function to streamline this process.

### Key Environment Parameters

| Parameter | Description |
|-----------|-------------|
| `env_name` | Name of the OpenAI Gym environment (e.g., "LunarLanderContinuous-v2") |
| `num_envs` | Number of environment instances (for vectorized environments) |
| `max_step` | Maximum number of steps per episode |
| `state_dim` | Dimension of the state/observation space |
| `action_dim` | Dimension of the action space |
| `if_discrete` | Boolean indicating if the action space is discrete |
| `target_return` | Target return value for evaluating agent performance |

Example environment configuration:

```python
env_func = gym.make
env_args = {
    "num_envs": 1,
    "env_name": "LunarLanderContinuous-v2",
    "max_step": 1000,
    "state_dim": 8,
    "action_dim": 2,
    "if_discrete": False,
    "target_return": 200,
}
```

Sources:
- [examples/tutorial_LunarLanderContinous-v2.py:10-20]()
- [tutorial_LunarLanderContinuous_v2.ipynb:191-202]()
- [tutorial_BipedalWalker_v3.ipynb:153-165]()
- [docs/source/helloworld/env.rst:8]()

## Integrating with Training System

The environment is integrated with the training system through the `Arguments` or `Config` class, which configures the agent, environment, and training parameters.

```mermaid
flowchart TD
    subgraph "Configuration"
        EnvArgs["Environment Arguments"]
        AgentClass["Agent Class"]
        EnvFunc["Environment Function\n(gym.make)"]
    end
    
    subgraph "Arguments/Config Class"
        ConfigInit["Initialize Config"]
        SetHyperparams["Set Hyperparameters"]
    end
    
    subgraph "Training Process"
        TrainFunc["train_agent() or\ntrain_and_evaluate()"]
        Interaction["Agent-Environment\nInteraction"]
        Evaluation["Performance\nEvaluation"]
    end
    
    EnvArgs --> ConfigInit
    AgentClass --> ConfigInit
    EnvFunc --> ConfigInit
    
    ConfigInit --> SetHyperparams
    SetHyperparams --> TrainFunc
    TrainFunc --> Interaction
    Interaction --> Evaluation
```

Example configuration and training:

```python
# Import components
from elegantrl.agents import AgentPPO
from elegantrl.train.config import get_gym_env_args, Arguments
from elegantrl.train.run import train_and_evaluate

# Create environment arguments
env_args = get_gym_env_args(gym.make("Hopper-v3"), if_print=False)

# Configure arguments
args = Arguments(AgentPPO, env_func=gym.make, env_args=env_args)
args.batch_size = 2**16
args.eval_times = 2**4
args.max_memo = 2**16
args.target_step = 2**16

# Train the agent
train_and_evaluate(args)
```

Sources:
- [examples/tutorial_Hopper-v3.py:11-25]()
- [examples/tutorial_LunarLanderContinous-v2.py:21-28]()
- [tutorial_LunarLanderContinuous_v2.ipynb:202-226]()
- [tutorial_BipedalWalker_v3.ipynb:165-190]()

## Supported Environments

ElegantRL supports a wide range of OpenAI Gym environments, including:

| Environment Category | Examples |
|----------------------|----------|
| Classic Control | CartPole-v1, Pendulum-v1, Acrobot-v1 |
| Box2D | LunarLander-v2, LunarLanderContinuous-v2, BipedalWalker-v3 |
| MuJoCo | Hopper-v3, Walker2d-v3, HalfCheetah-v3, Humanoid-v3 |
| Atari | PongNoFrameskip-v4, BreakoutNoFrameskip-v4 |

Each environment has its own state and action space characteristics, which ElegantRL handles through its flexible integration layer.

Sources:
- [examples/tutorial_Hopper-v3.py:6-8]()
- [examples/tutorial_LunarLanderContinous-v2.py:10-14]()
- [tutorial_LunarLanderContinuous_v2.ipynb:32-34]()
- [tutorial_BipedalWalker_v3.ipynb:32-34]()

## Complete Workflow Diagram

The following diagram shows the complete workflow of integrating OpenAI Gym environments with ElegantRL:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        CreateEnv["gym.make(env_name)"]
        GetEnvArgs["get_gym_env_args()"]
        ConfigArgs["Configure Arguments/Config"]
    end
    
    subgraph "Training Setup"
        InitAgent["Initialize Agent"]
        InitBuffer["Initialize Replay Buffer"]
        InitEvaluator["Initialize Evaluator"]
    end
    
    subgraph "Training Loop"
        CollectExperience["Collect Experience\nfrom Environment"]
        UpdateAgent["Update Agent\nParameters"]
        EvaluateAgent["Evaluate Agent\nPerformance"]
        SaveModel["Save Best Model"]
    end
    
    CreateEnv --> GetEnvArgs
    GetEnvArgs --> ConfigArgs
    ConfigArgs --> InitAgent
    ConfigArgs --> InitBuffer
    ConfigArgs --> InitEvaluator
    
    InitAgent & InitBuffer & InitEvaluator --> CollectExperience
    CollectExperience --> UpdateAgent
    UpdateAgent --> EvaluateAgent
    EvaluateAgent --> SaveModel
    SaveModel --Loop--> CollectExperience
```

Sources:
- [examples/tutorial_Hopper-v3.py]()
- [examples/tutorial_LunarLanderContinous-v2.py]()
- [tutorial_LunarLanderContinuous_v2.ipynb]()
- [tutorial_BipedalWalker_v3.ipynb]()

## Example Usage

Here's a complete example of using ElegantRL with an OpenAI Gym environment (Hopper-v3):

1. Import necessary components:
```python
import gym
from elegantrl.agents import AgentPPO
from elegantrl.train.config import get_gym_env_args, Arguments
from elegantrl.train.run import train_and_evaluate
```

2. Set environment name and get environment arguments:
```python
env_name = "Hopper-v3"
env_args = get_gym_env_args(gym.make(env_name), if_print=False)
```

3. Configure arguments for training:
```python
args = Arguments(AgentPPO, env_func=gym.make, env_args=env_args)
args.batch_size = 2**16
args.eval_times = 2**4
args.max_memo = 2**16
args.target_step = 2**16
```

4. Train and evaluate the agent:
```python
train_and_evaluate(args)
```

Sources:
- [examples/tutorial_Hopper-v3.py:1-25]()

## Conclusion

ElegantRL provides a flexible and efficient integration with OpenAI Gym environments, allowing researchers and practitioners to focus on reinforcement learning algorithm development rather than environment interface details. The integration handles environment information extraction, environment setup, and the interaction between agents and environments during training.

By standardizing the interface to Gym environments, ElegantRL enables easy experimentation with different environments and algorithms, facilitating research and comparison of reinforcement learning methods.

---

# Page: Isaac Gym Integration

# Isaac Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/about/cloud.rst](docs/source/about/cloud.rst)
- [docs/source/about/overview.rst](docs/source/about/overview.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/hterm.rst](docs/source/tutorial/hterm.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)

</details>



## Purpose and Scope

This page documents the integration of NVIDIA Isaac Gym with ElegantRL, focusing on how to leverage GPU-accelerated physics simulations for massively parallel reinforcement learning training. Isaac Gym enables running thousands of simulation environments simultaneously on a single GPU, providing 2-3 orders of magnitude speedup compared to traditional CPU-based simulators. This integration is particularly valuable for complex robotics control tasks.

For information about standard OpenAI Gym integration, see [OpenAI Gym Integration](#5.1). For creating custom vectorized environments, see [Vectorized Environments](#5.3).

## Integration Architecture

### Isaac Gym Components and ElegantRL Integration

```mermaid
graph TD
    subgraph "ElegantRL Framework"
        Agent["Agent Classes"]
        Training["Training System"]
        Evaluator["Evaluator"]
        EnvWrapper["Environment Wrappers"]
    end
    
    subgraph "Isaac Gym Integration"
        IsaacVecEnv["IsaacVecEnv\n(Vectorized Environment)"]
        IsaacOneEnv["IsaacOneEnv\n(Single Environment)"]
    end
    
    subgraph "NVIDIA Isaac Gym"
        TensorAPI["Tensor API"]
        PhysX["NVIDIA PhysX Engine"]
        RoboticsEnvs["Robotics Environments\n(Ant, Humanoid, etc.)"]
    end
    
    Agent --> Training
    Training --> IsaacVecEnv
    Evaluator --> IsaacOneEnv
    EnvWrapper --> IsaacVecEnv
    EnvWrapper --> IsaacOneEnv
    
    IsaacVecEnv --> TensorAPI
    IsaacOneEnv --> TensorAPI
    TensorAPI --> PhysX
    PhysX --> RoboticsEnvs
```

Sources: [docs/source/tutorial/isaacgym.rst:9-23]()

The integration consists of two primary wrapper classes:

1. `IsaacVecEnv`: Handles multiple parallel environments running on a GPU, used for training to leverage massive parallelism.
2. `IsaacOneEnv`: Wraps a single environment, typically used for evaluation purposes.

These wrappers implement standard environment interfaces in ElegantRL, allowing seamless interaction between agents and Isaac Gym environments.

## Key Features

- **GPU-accelerated physics simulation**: Run hundreds of thousands of simulation steps per second on a single GPU
- **Direct tensor access**: Access physics buffers directly as PyTorch tensors without CPU bottlenecks
- **High-fidelity robotics simulation**: Various environment sensors for position, velocity, force, torque, etc.
- **URDF/MJCF support**: Import standard robotics model formats with automatic mesh decomposition

Sources: [docs/source/tutorial/isaacgym.rst:14-23]()

## Installation and Setup

### Prerequisites

1. Install Isaac Gym from NVIDIA developer portal: https://developer.nvidia.com/isaac-gym
2. Install ElegantRL and dependencies

### Import Order

Important: Isaac Gym modules must be imported before PyTorch:

```python
import isaacgym
import torch  # import torch after importing Isaac Gym modules
from elegantrl.envs.IsaacGym import IsaacVecEnv, IsaacOneEnv
```

Sources: [docs/source/tutorial/isaacgym.rst:32-33](), [docs/source/tutorial/elegantrl-podracer.rst:75-79]()

## Environment Configuration

### Basic Configuration

Create an environment configuration for Isaac Gym environments:

```python
env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,         # Number of parallel environments
    'env_name': 'Ant',       # Environment name
    'max_step': 1000,        # Maximum steps per episode
    'state_dim': 60,         # State space dimension
    'action_dim': 8,         # Action space dimension
    'if_discrete': False,    # Continuous action space
    'target_return': 14000.0,# Target return for evaluation
    'device_id': None,       # GPU device ID (set by worker)
    'if_print': False,       # Print debug information
}
```

Sources: [docs/source/tutorial/isaacgym.rst:68-80]()

## Parallel Environment Architecture

### Worker Parallelism with Isaac Gym

```mermaid
graph LR
    subgraph "GPU Device"
        subgraph "IsaacVecEnv"
            Env1["Environment 1"]
            Env2["Environment 2"]
            Env3["Environment 3"]
            EnvDots["..."]
            EnvN["Environment N\n(N=thousands)"]
        end
    end
    
    Agent["Agent"] -- "Batch of actions" --> IsaacVecEnv
    IsaacVecEnv -- "Batch of observations,\nrewards, dones" --> Agent
```

Sources: [docs/source/tutorial/isaacgym.rst:14-23]()

The key to Isaac Gym's performance is its ability to run thousands of environment instances in parallel on a single GPU. Unlike traditional VecEnv implementations that parallelize across CPU cores, Isaac Gym performs all physics simulations directly on the GPU, completely avoiding CPU-GPU transfers during training.

The agent sends a batch of actions to all environments at once, and receives a batch of observations, rewards, and done flags in return, all as PyTorch tensors already on the GPU.

## Training With Isaac Gym

### Basic Training Setup

```python
from elegantrl.agents.AgentPPO import AgentPPO
from elegantrl.train.config import Arguments
from elegantrl.train.run import train_and_evaluate_mp

# Initialize with vectorized environment for training
args = Arguments(agent=AgentPPO, env_func=env_func, env_args=env_args)

# Set up a single environment for evaluation
args.eval_env_func = IsaacOneEnv
args.eval_env_args = args.env_args.copy()
args.eval_env_args['env_num'] = 1

# Configure hyperparameters
args.net_dim = 2 ** 9
args.batch_size = args.net_dim * 4
args.target_step = args.max_step
args.repeat_times = 2 ** 4

args.save_gap = 2 ** 9
args.eval_gap = 2 ** 8
args.eval_times1 = 2 ** 0
args.eval_times2 = 2 ** 2

# Configure worker and GPU settings
args.worker_num = 1  # Always 1 for IsaacVecEnv (parallelism handled internally)
args.learner_gpus = 0
train_and_evaluate_mp(args)
```

Sources: [docs/source/tutorial/isaacgym.rst:87-111]()

Note: When using `IsaacVecEnv`, always set `worker_num = 1` since the parallelism is handled internally by the Isaac Gym environment rather than by multiple worker processes.

### Training Data Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Training as "Training System"
    participant IsaacVecEnv
    participant Evaluator
    participant IsaacOneEnv
    
    Agent->>Training: Initialize agent
    Training->>IsaacVecEnv: Create environments (env_num)
    IsaacVecEnv->>Training: Return initial states
    
    loop Training Iteration
        Training->>Agent: Get policy
        Agent->>IsaacVecEnv: Sample batch of actions
        IsaacVecEnv->>IsaacVecEnv: Step all environments in parallel on GPU
        IsaacVecEnv->>Agent: Return states, rewards, dones
        Agent->>Agent: Update policy network
    end
    
    Agent->>Evaluator: Evaluate current policy
    Evaluator->>IsaacOneEnv: Run evaluation episodes
    IsaacOneEnv->>Evaluator: Return evaluation metrics
    Evaluator->>Agent: Update best policy if improved
```

Sources: [docs/source/tutorial/isaacgym.rst:60-111]()

## Performance Benchmarks

ElegantRL with Isaac Gym integration shows significant performance improvements compared to traditional frameworks:

| Environment | Framework               | Training Time  | Sample Efficiency |
|-------------|------------------------|----------------|-------------------|
| Ant         | ElegantRL + Isaac Gym  | ~10 minutes    | Significantly better |
| Ant         | RLlib + MuJoCo         | Hours          | Comparable        |
| Humanoid    | ElegantRL + Isaac Gym  | ~30 minutes    | Significantly better |
| Humanoid    | RLlib + MuJoCo         | Days           | Comparable        |

Sources: [docs/source/tutorial/isaacgym.rst:45-55]()

## Advanced Usage: Tournament-based Ensemble Training

The massive parallelism of Isaac Gym makes it ideal for population-based training approaches like tournament-based ensemble training.

### Tournament Architecture

```mermaid
graph TD
    subgraph "Tournament System"
        Orchestrator["Orchestrator"]
        Leaderboard["Performance Leaderboard"]
        Tournament["Tournament Selection"]
    end
    
    subgraph "Multiple GPUs"
        AgentA["Agent A (GPU 0)"]
        AgentB["Agent B (GPU 1)"]
        AgentC["Agent C (GPU 2)"]
        AgentDots["..."]
        AgentN["Agent N (GPU N)"]
    end
    
    subgraph "Isaac Gym Environments"
        VecEnvA["IsaacVecEnv (1024 envs)"]
        VecEnvB["IsaacVecEnv (1024 envs)"]
        VecEnvC["IsaacVecEnv (1024 envs)"]
        VecEnvDots["..."]
        VecEnvN["IsaacVecEnv (1024 envs)"]
    end
    
    Orchestrator --> AgentA
    Orchestrator --> AgentB
    Orchestrator --> AgentC
    Orchestrator --> AgentDots
    Orchestrator --> AgentN
    
    AgentA --> VecEnvA
    AgentB --> VecEnvB
    AgentC --> VecEnvC
    AgentDots --> VecEnvDots
    AgentN --> VecEnvN
    
    AgentA --> Leaderboard
    AgentB --> Leaderboard
    AgentC --> Leaderboard
    AgentDots --> Leaderboard
    AgentN --> Leaderboard
    
    Leaderboard --> Tournament
    Tournament --> Orchestrator
```

Sources: [docs/source/tutorial/elegantrl-podracer.rst:10-38]()

### Implementation Example

```python
# Tournament-based ensemble training configuration
args.worker_num = 1  # Always 1 for IsaacVecEnv
args.learner_gpus = [(i,) for i in range(0, 8)]  # 8 agents on 8 GPUs

# Start tournament-based training
train_and_evaluate_mp(args, python_path='.../bin/python3')
```

Sources: [docs/source/tutorial/elegantrl-podracer.rst:70-119]()

In tournament-based training:
1. Multiple agents train in parallel on different GPUs
2. Each agent uses an `IsaacVecEnv` with thousands of environments
3. Agents are periodically evaluated and ranked on a leaderboard
4. The tournament selection process evolves the population of agents
5. Training continues until convergence or a time limit is reached

This approach leverages both the massive parallelism within each GPU (via Isaac Gym) and the parallelism across multiple GPUs, making it highly efficient for complex robotics tasks.

## Summary

The integration of Isaac Gym with ElegantRL enables:

1. Massive parallelism with thousands of environments on a single GPU
2. Training speedups of 2-3 orders of magnitude compared to CPU-based simulators
3. Complex robotics simulations with high-fidelity physics
4. Advanced training methods like tournament-based ensemble training

This makes it particularly suitable for research in robotics and other domains requiring complex physical simulations.

Sources: [docs/source/tutorial/isaacgym.rst:9-23](), [docs/source/about/overview.rst:17-25]()

---

# Page: Vectorized Environments

# Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)
- [examples/plan_BipedalWalker-v3.py](examples/plan_BipedalWalker-v3.py)
- [examples/plan_DDPG_H.py](examples/plan_DDPG_H.py)
- [examples/plan_Hopper-v2_H.py](examples/plan_Hopper-v2_H.py)
- [examples/plan_Isaac_Gym.py](examples/plan_Isaac_Gym.py)
- [examples/plan_PPO_H.py](examples/plan_PPO_H.py)
- [requirements.txt](requirements.txt)
- [tutorial_Pendulum_v1.ipynb](tutorial_Pendulum_v1.ipynb)

</details>



## Overview

Vectorized environments are a core component of ElegantRL that enable massively parallel simulation for reinforcement learning training. By running multiple environment instances simultaneously, vectorized environments dramatically accelerate the data collection process, which is often a bottleneck in reinforcement learning. This page explains how vectorized environments work in ElegantRL, how to create them, and how to use them effectively.

For information about specific environment integrations like OpenAI Gym, see [OpenAI Gym Integration](#5.1) or for NVIDIA Isaac Gym, see [Isaac Gym Integration](#5.2).

Sources: [docs/source/tutorial/Creating_VecEnv.rst:1-5](), [docs/source/tutorial/isaacgym.rst:1-9]()

## How Vectorized Environments Work

Vectorized environments in ElegantRL allow multiple instances of an environment to be simulated in parallel, rather than sequentially. This parallel execution is typically accelerated using GPU tensor operations, enabling thousands of environment steps to be processed simultaneously.

### Vectorized Environment Architecture

```mermaid
flowchart LR
    subgraph "Agent"
        Policy["Policy Network"]
    end
    
    subgraph "VectorizedEnvironment"
        EnvBatch["Environment Batch"]
        
        subgraph "Environments"
            Env1["Environment 1"]
            Env2["Environment 2"]
            EnvN["Environment N"]
            Env2 -.- EnvN
        end
        
        EnvBatch --> Environments
        Environments --> BatchedOutput["Batched Observations,\nRewards, Done Signals"]
    end
    
    Policy -->|"Batch of Actions"| EnvBatch
    BatchedOutput -->|"Batch of States,\nRewards, Dones"| Policy
    
    style VectorizedEnvironment stroke-width:2px
```

In this architecture, a single policy network interacts with multiple environment instances simultaneously. The policy produces a batch of actions, which are distributed to each environment instance. Each environment processes its action, and the resulting observations, rewards, and done signals are collected and returned as batched tensors.

Sources: [docs/source/tutorial/Creating_VecEnv.rst:10-20](), [docs/source/tutorial/isaacgym.rst:10-30]()

### Data Flow in Vectorized Environments

```mermaid
sequenceDiagram
    participant Agent
    participant VecEnv as "Vectorized Environment"
    participant GPU as "GPU Memory"
    
    Note over VecEnv: Initialize N environment instances
    VecEnv->>GPU: Allocate tensors for states, actions, rewards
    VecEnv->>Agent: Return initial states (batch)
    
    loop For each timestep
        Agent->>GPU: Compute batch of actions
        GPU->>VecEnv: Send actions batch
        VecEnv->>GPU: Compute transitions in parallel
        VecEnv->>GPU: Compute rewards in parallel
        VecEnv->>GPU: Check terminal states
        VecEnv->>Agent: Return next_states, rewards, dones (batches)
    end
```

This diagram illustrates how data flows between the agent, vectorized environment, and GPU memory during training. All operations on environment states, actions, and rewards are batched and processed in parallel on the GPU for maximum efficiency.

Sources: [docs/source/tutorial/Creating_VecEnv.rst:65-112]()

## Creating Custom Vectorized Environments

ElegantRL allows you to create custom vectorized environments that run on GPUs. Here's how to structure a GPU-accelerated vectorized environment:

1. **Initialize Environment Parameters**: Set up parameters for multiple environment instances.
2. **Use PyTorch Tensors**: Store environment states as PyTorch tensors on GPU.
3. **Implement Reset Function**: Initialize all environments simultaneously.
4. **Implement Step Function**: Process transitions, rewards, and terminal states in parallel.

### Structure of a Custom Vectorized Environment

```mermaid
classDiagram
    class VectorizedEnv {
        +int env_num
        +device GPU device
        +tensor states
        +tensor actions
        +tensor rewards
        +tensor dones
        +__init__(env_num, device_id)
        +reset() tensor
        +step(actions) tuple
        +get_state() tensor
    }
    
    class ChasingVecEnv {
        +tensor p0s
        +tensor v0s
        +tensor p1s
        +tensor v1s
        +tensor distances
        +array current_steps
        +__init__(dim, env_num, device_id)
        +reset() tensor
        +step(action1s) tuple
        +reset_env_i(env_i) void
        +get_state() tensor
    }
    
    VectorizedEnv <|-- ChasingVecEnv
```

The diagram above shows the structure of a vectorized environment. The base class defines common functionality, while specific implementations like `ChasingVecEnv` extend it with environment-specific logic.

Sources: [docs/source/tutorial/Creating_VecEnv.rst:15-70]()

### Key Implementation Considerations

1. **Tensor Operations**: Use PyTorch tensor operations for parallel computation.
2. **Reset Individual Environments**: Handle resetting individual environments when they reach terminal states.
3. **Memory Efficiency**: Reuse tensors when possible to minimize memory usage.

This example shows the step function implementation pattern for vectorized environments:

```python
def step(self, actions):
    # Transition function using tensor operations
    # Reward function using tensor operations
    # Check terminal state (may require sequential processing)
    # Return (next_states, rewards, dones, info) as tensors
```

Sources: [docs/source/tutorial/Creating_VecEnv.rst:72-112]()

## Integration with NVIDIA Isaac Gym

ElegantRL provides built-in support for NVIDIA Isaac Gym, a GPU-accelerated physics simulation platform that enables massively parallel simulation of complex environments.

### Isaac Gym Architecture

```mermaid
flowchart TD
    subgraph "ElegantRL"
        IsaacVecEnv["IsaacVecEnv Wrapper"]
        IsaacOneEnv["IsaacOneEnv (for evaluation)"]
        Agent["Agent (e.g., AgentPPO)"]
    end
    
    subgraph "Isaac Gym"
        PhysX["NVIDIA PhysX"]
        TensorAPI["Tensor API"]
        Environments["Physics Environments"]
    end
    
    Agent -->|"Actions Tensor"| IsaacVecEnv
    IsaacVecEnv -->|"Observations, Rewards, Dones"| Agent
    IsaacVecEnv --> TensorAPI
    TensorAPI --> PhysX
    PhysX --> Environments
    
    style IsaacVecEnv stroke-width:2px
```

This diagram shows how ElegantRL's `IsaacVecEnv` wrapper interfaces with NVIDIA Isaac Gym to enable high-performance physics simulation. The wrapper communicates with Isaac Gym's Tensor API, which directly accesses physics buffers as PyTorch tensors without CPU bottlenecks.

Sources: [docs/source/tutorial/isaacgym.rst:9-33](), [examples/plan_Isaac_Gym.py:1-30]()

### Using Isaac Gym in ElegantRL

ElegantRL provides the `IsaacVecEnv` and `IsaacOneEnv` wrappers to interface with Isaac Gym:

```python
# Import necessary modules
from elegantrl.envs.IsaacGym import IsaacVecEnv, IsaacOneEnv

# Create an Isaac Gym environment
env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,  # Number of parallel environments
    'env_name': 'Ant',  # Environment name
    'max_step': 1000,  # Maximum steps per episode
    'state_dim': 60,   # State dimension
    'action_dim': 8,   # Action dimension
    'if_discrete': False,
    'target_return': 14000.0,
    'device_id': 0,    # GPU device ID
}
```

The `IsaacVecEnv` wrapper manages thousands of parallel environments running on the GPU, while `IsaacOneEnv` is used for evaluation with a single environment instance.

Sources: [docs/source/tutorial/isaacgym.rst:57-81](), [examples/plan_Isaac_Gym.py:14-27]()

## Vectorized Environment Performance

Vectorized environments provide substantial performance improvements for reinforcement learning training, especially when utilizing GPU acceleration.

| Environment Type | Environments | Steps/Second | Memory Usage | Hardware |
|-----------------|--------------|--------------|--------------|----------|
| Sequential Gym  | 1            | ~100-1,000   | Low          | CPU      |
| Vectorized Gym  | ~100         | ~10,000      | Medium       | CPU      |
| Isaac Gym       | 4,096        | ~100,000+    | High         | GPU      |
| Isaac Gym       | 16,384+      | ~400,000+    | Very High    | GPU      |

The table above shows the approximate performance scaling of different environment configurations. Isaac Gym can achieve 2-3 orders of magnitude speedup compared to traditional sequential environments.

Sources: [docs/source/tutorial/isaacgym.rst:40-56]()

## Using Vectorized Environments in Training

To train with vectorized environments in ElegantRL, follow these steps:

1. **Define Environment**: Create or select a vectorized environment.
2. **Configure Agent**: Set up the agent to interact with the vectorized environment.
3. **Specify Training Parameters**: Configure batch size, horizon length, and other parameters.
4. **Start Training**: Use the appropriate training function.

### Configuration Example

```python
from elegantrl.train.config import Arguments
from elegantrl.agents.AgentPPO import AgentPPO

# Initialize agent and environment
args = Arguments(AgentPPO, env_func=env_func, env_args=env_args)

# Set evaluation environment (often a single instance)
args.eval_env_func = IsaacOneEnv
args.eval_env_args = args.env_args.copy()
args.eval_env_args['env_num'] = 1

# Configure training parameters
args.net_dim = 2 ** 9
args.batch_size = args.net_dim * 4
args.target_step = args.max_step
args.repeat_times = 2 ** 4

# Start training with vectorized environments
args.worker_num = 1  # For vectorized environments, typically use 1 worker
args.learner_gpus = 0  # GPU ID
train_and_evaluate_mp(args)
```

Sources: [docs/source/tutorial/isaacgym.rst:83-111](), [examples/plan_Isaac_Gym.py:28-50]()

## Scaling to Multiple GPUs

ElegantRL supports scaling vectorized environments across multiple GPUs for even greater parallelism:

```python
# Single-process training on one GPU
args.learner_gpus = 0
train_and_evaluate(args)

# Multi-process training on one GPU
args.learner_gpus = 0
train_and_evaluate_mp(args)

# Multi-GPU training
args.learner_gpus = [0, 1, 2, 3]  # Specify GPU IDs
train_and_evaluate_mp(args)

# Tournament-based ensemble training on multiple GPUs
args.learner_gpus = [[i, ] for i in range(4)]  # [[0,], [1, ], [2, ], [3, ]]
train_and_evaluate_mp(args, python_path="path/to/python")
```

Sources: [docs/source/tutorial/BipedalWalker-v3.rst:95-129](), [examples/plan_BipedalWalker-v3.py:27-46]()

## Advanced Topic: Tournament-based Ensemble Training

For large-scale vectorized environment training, ElegantRL supports tournament-based ensemble training, which can scale to hundreds of GPUs on cloud platforms.

```mermaid
flowchart TD
    subgraph "Tournament Structure"
        Orchestrator["Orchestrator"]
        Leaderboard["Leaderboard"]
        Generator["Generator"]
        
        subgraph "Training Pool"
            Agent1["Agent Pod 1"]
            Agent2["Agent Pod 2"]
            AgentN["Agent Pod N"]
            Agent2 -.- AgentN
        end
        
        subgraph "Agent Pod Structure"
            Pod["Agent Pod"]
            VecEnv["Vectorized Environment"]
            Learner["Learner"]
            Evaluator["Evaluator"]
            
            VecEnv -->|"States, Rewards"| Learner
            Learner -->|"Actions"| VecEnv
            Learner --> Evaluator
        end
    end
    
    Orchestrator -->|"Instantiate"| Training Pool
    Generator -->|"Initialize"| Training Pool
    Training Pool -->|"Update"| Leaderboard
    Leaderboard -->|"Select"| Generator
    
    style VecEnv stroke-width:2px
```

In this architecture, each agent pod contains a vectorized environment for efficient training. The orchestrator manages the creation and termination of pods, while the leaderboard tracks performance and guides evolution of the agent population.

Sources: [docs/source/tutorial/elegantrl-podracer.rst:10-38]()

## Conclusion

Vectorized environments are a powerful feature in ElegantRL that enable massively parallel simulation for reinforcement learning. By leveraging GPU acceleration, ElegantRL can train agents on thousands of environment instances simultaneously, dramatically reducing training time.

Whether using custom vectorized environments or integrating with specialized platforms like NVIDIA Isaac Gym, the parallel simulation capabilities of ElegantRL make it possible to tackle complex reinforcement learning problems efficiently at scale.

---

# Page: Extensions and Applications

# Extensions and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/agents/MAgentMADDPG.py](elegantrl/agents/MAgentMADDPG.py)
- [rlsolver/data/syn_BA/BA_100_ID0.txt](rlsolver/data/syn_BA/BA_100_ID0.txt)
- [rlsolver/methods/VRPTW_algs/ESPPRC1.py](rlsolver/methods/VRPTW_algs/ESPPRC1.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC2.py](rlsolver/methods/VRPTW_algs/ESPPRC2.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo2.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo2.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo3.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo3.py)
- [rlsolver/methods/VRPTW_algs/Label.py](rlsolver/methods/VRPTW_algs/Label.py)
- [rlsolver/methods/VRPTW_algs/Vehicle.py](rlsolver/methods/VRPTW_algs/Vehicle.py)
- [rlsolver/methods/VRPTW_algs/column_generation.py](rlsolver/methods/VRPTW_algs/column_generation.py)
- [rlsolver/methods/VRPTW_algs/config.py](rlsolver/methods/VRPTW_algs/config.py)
- [rlsolver/methods/VRPTW_algs/impact_heuristic.py](rlsolver/methods/VRPTW_algs/impact_heuristic.py)
- [rlsolver/methods/VRPTW_algs/util.py](rlsolver/methods/VRPTW_algs/util.py)
- [rlsolver/methods/config.py](rlsolver/methods/config.py)
- [rlsolver/methods/util.py](rlsolver/methods/util.py)
- [rlsolver/methods/util_evaluator.py](rlsolver/methods/util_evaluator.py)
- [rlsolver/methods/util_generate.py](rlsolver/methods/util_generate.py)
- [rlsolver/methods/util_read_data.py](rlsolver/methods/util_read_data.py)

</details>



This page documents the extended applications and use cases built on the ElegantRL framework. ElegantRL has been extended beyond standard reinforcement learning to solve complex optimization problems and support specialized domains. Here we cover the two major extensions: RLSolver for solving combinatorial optimization problems like the Vehicle Routing Problem with Time Windows (VRPTW), and Graph Optimization capabilities for solving various graph problems.

For information about reinforcement learning algorithms implemented in ElegantRL, see [Algorithms](#3).

## Overview of Extensions and Applications

The following diagram shows the main extensions and applications built on ElegantRL:

```mermaid
graph TD
    subgraph "ElegantRL Core Framework"
        RL["Reinforcement Learning Algorithms"]
    end
    
    RL --> RLSolver["RLSolver"]
    RL --> GraphOpt["Graph Optimization"]
    RL --> MARL["Multi-Agent RL Applications"]
    
    RLSolver --> VRPTW["VRPTW Solver"]
    
    VRPTW --> ESPPRC["ESPPRC Algorithm"]
    VRPTW --> ImpactHeuristic["Impact Heuristic"]
    VRPTW --> ColumnGeneration["Column Generation"]
    
    GraphOpt --> MaxCut["MaxCut Problem"]
    GraphOpt --> GraphPartitioning["Graph Partitioning"]
    GraphOpt --> MinVertexCover["Minimum Vertex Cover"]
    GraphOpt --> NumberPartitioning["Number Partitioning"]
    GraphOpt --> OtherProblems["Other Graph Problems\n(Knapsack, TSP, etc.)"]
    
    MARL --> MADDPG["MADDPG"]
    MARL --> MAPPO["MAPPO"]
    MARL --> QMix["QMix"]
```

Sources: [rlsolver/methods/config.py](), [elegantrl/agents/MAgentMADDPG.py]()

## RLSolver for VRPTW

The Vehicle Routing Problem with Time Windows (VRPTW) is a complex combinatorial optimization problem that involves finding optimal routes for a fleet of vehicles to serve customers within specific time windows. ElegantRL extends its capabilities to solve VRPTW through the RLSolver module.

### VRPTW Problem Architecture

The VRPTW solver in ElegantRL consists of three main approaches:

1. **ESPPRC (Elementary Shortest Path Problem with Resource Constraints)** - An exact algorithm that calculates optimal paths with time window and capacity constraints
2. **Impact Heuristic** - A greedy look-ahead heuristic for constructing feasible routes
3. **Column Generation** - An advanced optimization technique that decomposes the problem into master and subproblems

```mermaid
graph TD
    subgraph "Problem Domain Components"
        Config["Config Class\nVRPTW Parameters"]
        Customer["Customer Class\nTime Windows, Demands"]
        Vehicle["Vehicle Class\nRoutes, Schedules"]
        Label["Label Class\nPath Representation"]
    end
    
    subgraph "Solution Algorithms"
        ESPPRC1["ESPPRC Algorithm\nElementary Shortest Path\nwith Resource Constraints"]
        ImpactHeuristic["Impact Heuristic\nGreedy Look-ahead Insertion"]
        ColumnGeneration["Column Generation\nSet Partitioning Problem"]
    end
    
    Config --> ESPPRC1
    Config --> ImpactHeuristic
    Config --> ColumnGeneration
    
    Customer --> ESPPRC1
    Customer --> ImpactHeuristic
    
    Vehicle --> ESPPRC1
    Vehicle --> ImpactHeuristic
    
    ESPPRC1 --> Label
    
    ImpactHeuristic --> PathOutput["Output Paths"]
    ESPPRC1 --> PathOutput
    ColumnGeneration --> PathOutput
    
    ColumnGeneration --> ESPPRC1
    ColumnGeneration --> ImpactHeuristic
```

Sources: [rlsolver/methods/VRPTW_algs/ESPPRC1.py](), [rlsolver/methods/VRPTW_algs/ESPPRC2.py](), [rlsolver/methods/VRPTW_algs/impact_heuristic.py](), [rlsolver/methods/VRPTW_algs/column_generation.py](), [rlsolver/methods/VRPTW_algs/config.py]()

### Key Components of VRPTW Solver

#### 1. Configuration System

The `Config` class manages all VRPTW solver parameters:

- Problem instance data path
- Number of customers and vehicles
- Vehicle capacity
- Time window constraints
- Distance/duration calculations

The configuration system is defined in [rlsolver/methods/VRPTW_algs/config.py]().

#### 2. Customer and Vehicle Classes

The `Customer` class represents delivery locations with:
- Demand amounts
- Time window constraints (earliest and latest arrival times)
- Service duration

The `Vehicle` class manages:
- Routes (sequences of customers)
- Capacity constraints
- Schedule timings (arrival and departure times)

These classes are defined in [rlsolver/methods/VRPTW_algs/Customer.py]() and [rlsolver/methods/VRPTW_algs/Vehicle.py]().

#### 3. ESPPRC Algorithm

The Elementary Shortest Path Problem with Resource Constraints (ESPPRC) algorithm finds the shortest path through customers while respecting time windows and capacity constraints. The implementation supports:

- Forward labeling approach (ESPPRC1)
- Bidirectional labeling approach (ESPPRC2)
- Label dominance rules for pruning

The algorithm uses a `Label` class to track paths, with methods to check dominance and filter efficient labels.

Implementation details can be found in [rlsolver/methods/VRPTW_algs/ESPPRC1.py]() and [rlsolver/methods/VRPTW_algs/ESPPRC2.py]().

#### 4. Impact Heuristic

The impact heuristic is a greedy look-ahead algorithm that constructs routes by incrementally inserting customers based on calculated impacts. The impacts consider:

- Time window constraints
- Spatial proximity
- Effect on other customers' feasibility

Implementation can be found in [rlsolver/methods/VRPTW_algs/impact_heuristic.py]().

#### 5. Column Generation

The column generation approach uses mathematical decomposition to solve large-scale VRPTW instances:

1. Starts with an initial set of routes
2. Solves a restricted master problem (RMP) to find optimal route utilization
3. Uses dual variables to modify the subproblem (ESPPRC)
4. Generates new promising routes
5. Repeats until no more beneficial routes can be found

Implementation is available in [rlsolver/methods/VRPTW_algs/column_generation.py]().

#### Data Flow in VRPTW Solver

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputData["Instance Data\n(Solomon Benchmark)"]
        InputData --> DataReader["read_data_as_nxdigraph()"]
        DataReader --> Graph["NetworkX Graph"]
        DataReader --> CustomerList["List of Customers"]
    end
    
    subgraph "Solution Generation"
        Graph --> SolverAlgorithm["ESPPRC/Impact Heuristic/\nColumn Generation"]
        CustomerList --> SolverAlgorithm
        SolverAlgorithm --> Paths["Generated Paths"]
    end
    
    subgraph "Output Processing"
        Paths --> PathEvaluation["calc_dists_of_paths()\ncalc_demands_of_paths()\ncalc_durations_of_paths()"]
        PathEvaluation --> ResultWriter["write_result()"]
        ResultWriter --> OutputFile["Solution File"]
    end
```

Sources: [rlsolver/methods/VRPTW_algs/util.py:20-343]()

## Graph Optimization

ElegantRL provides capabilities for solving various graph optimization problems using reinforcement learning approaches. The supported graph problems include:

- MaxCut
- Graph Partitioning
- Minimum Vertex Cover
- Number Partitioning
- Binary Integer Linear Programming (BILP)
- Maximum Independent Set
- Knapsack
- Set Cover
- Graph Coloring
- Traveling Salesman Problem (TSP)

### Graph Problem-Solving Architecture

```mermaid
flowchart TD
    subgraph "Graph Data Management"
        GraphData["Graph Data Files"]
        GraphGenerator["Graph Generator"]
        
        GraphData --> GraphReader["read_nxgraph()\nread_graphlist()"]
        GraphGenerator --> GenerateGraph["generate_graph()\ngenerate_write_distribution()"]
        
        GraphReader --> GraphRepresentation["Graph Representation\n(NetworkX, Adjacency Matrix)"]
        GenerateGraph --> GraphRepresentation
    end
    
    subgraph "Problem Definition"
        ProblemEnum["Problem Enum\n(MaxCut, TSP, etc.)"]
        ProblemConfig["Problem Configuration"]
        
        ProblemEnum --> ProblemFormulation["Problem Formulation"]
        ProblemConfig --> ProblemFormulation
        GraphRepresentation --> ProblemFormulation
    end
    
    subgraph "Solution Methods"
        RLApproach["RL-based Solvers"]
        OptimizationApproach["Traditional Optimization\n(Gurobi, etc.)"]
        
        ProblemFormulation --> RLApproach
        ProblemFormulation --> OptimizationApproach
    end
    
    subgraph "Evaluation"
        RLApproach --> SolutionEvaluation["Solution Evaluation"]
        OptimizationApproach --> SolutionEvaluation
        SolutionEvaluation --> ResultsWriter["write_result()"]
    end
```

Sources: [rlsolver/methods/config.py](), [rlsolver/methods/util.py](), [rlsolver/methods/util_read_data.py](), [rlsolver/methods/util_generate.py]()

### Key Components of Graph Optimization

#### 1. Graph Representation and Management

The framework supports multiple graph formats and provides utilities for:

- Reading graphs from files
- Generating synthetic graphs (Barabasi-Albert, Erdos-Renyi, PowerLaw)
- Converting between different graph representations (NetworkX, adjacency matrix)
- Visualization tools

The core utilities are defined in [rlsolver/methods/util_read_data.py]() and [rlsolver/methods/util_generate.py]().

#### 2. Problem Types

Graph problems are defined as an enumeration in [rlsolver/methods/config.py:7-19]():

```
@unique
class Problem(Enum):
    maxcut = "maxcut"
    graph_partitioning = "graph_partitioning"
    minimum_vertex_cover = "minimum_vertex_cover"
    number_partitioning = "number_partitioning"
    bilp = "bilp"
    maximum_independent_set = "maximum_independent_set"
    knapsack = "knapsack"
    set_cover = "set_cover"
    graph_coloring = "graph_coloring"
    tsp = "tsp"
```

#### 3. Graph Utilities

The framework provides extensive utilities for working with graphs:

- Graph conversion functions between different formats
- Distance matrix calculations
- Adjacency matrix operations
- Boolean graph representations
- Path and trajectory evaluations

These utilities are defined in [rlsolver/methods/util.py]() and related files.

#### 4. Solution Evaluation

The `Evaluator` class in [rlsolver/methods/util_evaluator.py]() provides functionality for:

- Tracking solution quality over time
- Storing the best solutions found
- Visualizing solution progress
- Encoding/decoding solutions in compact formats

## Multi-Agent Reinforcement Learning Applications

ElegantRL extends beyond single-agent reinforcement learning to support multi-agent systems through several algorithm implementations:

```mermaid
graph TD
    subgraph "Multi-Agent Architecture"
        AgentBase["AgentBase"]
        MABase["Multi-Agent Base"]
        
        AgentBase --> MABase
        
        MABase --> MADDPG["AgentMADDPG"]
        MABase --> MAPPO["AgentMAPPO"]
        MABase --> MATD3["AgentMATD3"]
        MABase --> QMix["AgentQMix"]
        MABase --> VDN["AgentVDN"]
        
        MADDPG --> IndividualAgents["Individual Agent\nNeural Networks"]
        IndividualAgents --> JointAction["Joint Action Selection"]
        IndividualAgents --> CentralizedTraining["Centralized Training\nDecentralized Execution"]
    end
```

Source: [elegantrl/agents/MAgentMADDPG.py]()

### Multi-Agent DDPG (MADDPG)

The Multi-Agent Deep Deterministic Policy Gradient algorithm supports:
- Multiple agents with individual policies
- Centralized training with decentralized execution
- Handling mixed cooperative-competitive environments

Key features of the implementation include:
- Individual critics that take actions of all agents as input
- Soft target network updates
- Experience replay with multi-agent trajectories

The implementation details can be found in [elegantrl/agents/MAgentMADDPG.py]().

## Summary

ElegantRL provides flexible extensions for applying reinforcement learning to complex problems beyond standard RL benchmarks:

1. **RLSolver for VRPTW**: Combines exact algorithms, heuristics, and mathematical optimization techniques to solve vehicle routing problems.

2. **Graph Optimization**: Supports multiple graph problem types with utilities for graph representation, manipulation, and solution evaluation.

3. **Multi-Agent RL**: Implements several multi-agent algorithms for cooperative and competitive scenarios.

These extensions demonstrate the versatility of the ElegantRL framework and its applicability to real-world optimization problems.

Sources: [rlsolver/methods/config.py](), [rlsolver/methods/VRPTW_algs/util.py](), [rlsolver/methods/util.py](), [elegantrl/agents/MAgentMADDPG.py]()

---

# Page: RLSolver for VRPTW

# RLSolver for VRPTW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elegantrl/agents/MAgentMADDPG.py](elegantrl/agents/MAgentMADDPG.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC1.py](rlsolver/methods/VRPTW_algs/ESPPRC1.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC2.py](rlsolver/methods/VRPTW_algs/ESPPRC2.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo2.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo2.py)
- [rlsolver/methods/VRPTW_algs/ESPPRC_demo3.py](rlsolver/methods/VRPTW_algs/ESPPRC_demo3.py)
- [rlsolver/methods/VRPTW_algs/Label.py](rlsolver/methods/VRPTW_algs/Label.py)
- [rlsolver/methods/VRPTW_algs/Vehicle.py](rlsolver/methods/VRPTW_algs/Vehicle.py)
- [rlsolver/methods/VRPTW_algs/column_generation.py](rlsolver/methods/VRPTW_algs/column_generation.py)
- [rlsolver/methods/VRPTW_algs/config.py](rlsolver/methods/VRPTW_algs/config.py)
- [rlsolver/methods/VRPTW_algs/impact_heuristic.py](rlsolver/methods/VRPTW_algs/impact_heuristic.py)
- [rlsolver/methods/VRPTW_algs/util.py](rlsolver/methods/VRPTW_algs/util.py)

</details>



## Purpose and Scope

This document describes the Vehicle Routing Problem with Time Windows (VRPTW) solver implemented within the ElegantRL framework. The RLSolver for VRPTW provides algorithms to find optimal routes for a fleet of vehicles serving customers with specific time windows, while minimizing travel distance and satisfying vehicle capacity constraints. This implementation includes exact algorithms such as ESPPRC (Elementary Shortest Path Problem with Resource Constraints), optimization techniques like Column Generation, and heuristic methods like the Impact Heuristic.

## System Overview

```mermaid
graph TD
    subgraph "VRPTW Solver Components"
        Config["Config\n(Parameter Settings)"] --> Reader["Data Reader"]
        Reader --> GraphBuilder["Graph Builder"]
        GraphBuilder --> Graph["Problem Graph\n(nx.DiGraph)"]
        
        Graph --> Algorithms["Solution Algorithms"]
        
        subgraph "Algorithm Implementations"
            ESPPRC["ESPPRC\n(Exact Pathfinding)"]
            ColumnGen["Column Generation\n(Set Partitioning)"]
            Impact["Impact Heuristic\n(Greedy Approach)"]
        end
        
        Algorithms --> ESPPRC
        Algorithms --> ColumnGen
        Algorithms --> Impact
        
        ESPPRC --> |"generates"| Paths["Feasible Paths"]
        ColumnGen --> |"optimizes"| OptPaths["Optimal Path Set"]
        Impact --> |"constructs"| HeuristicPaths["Heuristic Paths"]
        
        Paths --> Evaluator["Solution Evaluator"]
        OptPaths --> Evaluator
        HeuristicPaths --> Evaluator
        
        Evaluator --> Results["Solution Output"]
    end
```

Sources: [rlsolver/methods/VRPTW_algs/ESPPRC1.py](), [rlsolver/methods/VRPTW_algs/column_generation.py](), [rlsolver/methods/VRPTW_algs/impact_heuristic.py](), [rlsolver/methods/VRPTW_algs/util.py]()

## Problem Definition and Representation

The VRPTW involves finding optimal routes for a fleet of vehicles to serve a set of customers, each with:
- Geographic location (x, y coordinates)
- Service demand (quantity to be delivered)
- Time window [earliest, latest] for service
- Service duration

Each vehicle has a limited capacity and must start and end at a depot, while the objective is to minimize the total travel distance while satisfying all constraints.

### Data Model

```mermaid
classDiagram
    class Customer {
        +id: int
        +name: string
        +demand: float
        +time_window_start: float
        +time_window_end: float
        +service_duration: float
        +is_depot: bool
        +is_origin: bool
        +is_destination: bool
        +forward_labels: List[Label]
        +backward_labels: List[Label]
        +extend_forward()
        +extend_backward()
        +calc_arrival_departure_time()
    }
    
    class Vehicle {
        +id: int
        +path_denoted_by_customers: List[Customer]
        +arrival_time_dict: Dict
        +departure_time_dict: Dict
        +succeed_insert_customer()
        +update_arrival_departure_time_by_path()
        +clear_if_insert3()
        +clear_if_insert6()
    }
    
    class Label {
        +id: int
        +name: string
        +forward: bool
        +cumulative_travel_cost: float
        +cumulative_duration: float
        +cumulative_demand: float
        +visitation_vector: List[bool]
        +path_denoted_by_names: List[string]
        +arrival_time_list: List[float]
        +departure_time_list: List[float]
        +dominate()
        +EFF()
        +create_label_for_orig()
        +create_label_for_dest()
    }
    
    class Config {
        +INSTANCE_NAME: string
        +NUM_PURE_CUSTOMERS: int
        +VEHICLE_CAPACITY: int
        +TRAVEL_DURATION_MATRIX: List[List]
        +TRAVEL_DIST_MATRIX: List[List]
        +TIME_WINDOW_START: Dict
        +TIME_WINDOW_END: Dict
        +ALG: Enum
    }
    
    Customer "1" --> "many" Label: has
    Vehicle "1" --> "many" Customer: visits
    Config "1" --> "*" Customer: configures
    Config "1" --> "*" Vehicle: configures
```

Sources: [rlsolver/methods/VRPTW_algs/Customer.py](), [rlsolver/methods/VRPTW_algs/Vehicle.py](), [rlsolver/methods/VRPTW_algs/Label.py](), [rlsolver/methods/VRPTW_algs/config.py]()

### Graph Representation

The VRPTW is represented as a directed graph:
- Nodes represent customers (including the depot as both origin and destination)
- Edges represent direct connections between locations
- Node attributes store time windows, demands, and service durations
- Edge attributes store travel durations and distances

This representation is created in the `read_data_as_nxdigraph` function, which parses benchmark data and constructs a NetworkX DiGraph.

```
read_data_as_nxdigraph(filename, num_pure_customers) -> (Graph, List[Customer])
```

Sources: [rlsolver/methods/VRPTW_algs/util.py:87-182]()

## Solution Approaches

### 1. ESPPRC Algorithm

The Elementary Shortest Path Problem with Resource Constraints (ESPPRC) is an exact algorithm for finding optimal paths that respect resource constraints like time windows and vehicle capacity.

```mermaid
flowchart LR
    Origin["Origin\nDepot"] --> |"create initial label"| StartLabel["Initial Label\n(cost=0, time=0, load=0)"]
    StartLabel --> |"extend to feasible customers"| LabelSet1["Label Set 1"]
    LabelSet1 --> |"apply dominance rules"| FilteredSet1["Filtered Label Set 1"]
    FilteredSet1 --> |"extend further"| LabelSet2["Label Set 2"]
    LabelSet2 --> |"apply dominance rules"| FilteredSet2["Filtered Label Set 2"]
    FilteredSet2 --> |"continue until reach destination"| DestLabels["Labels at Destination"]
    DestLabels --> |"select best by cost"| OptimalPaths["Optimal Paths"]
```

The algorithm works as follows:
1. Create an initial label at the origin depot
2. Iteratively extend labels to feasible customers
3. Apply dominance rules to eliminate suboptimal labels
4. Continue until reaching the destination depot
5. Select the best labels based on cost

Key functions:
- `ESPPRC1_unidirectional`: Main function implementing the unidirectional labeling algorithm
- `forward_loop`: Propagates labels forward through the graph
- `obtain_forward_paths`: Extracts final paths from destination labels

Sources: [rlsolver/methods/VRPTW_algs/ESPPRC1.py:53-66](), [rlsolver/methods/VRPTW_algs/ESPPRC2.py:51-85](), [rlsolver/methods/VRPTW_algs/ESPPRC2.py:119-137]()

#### Label Dominance

The efficiency of ESPPRC relies on label dominance to reduce the search space. A label dominates another if:
- Both labels are at the same node
- All resource consumptions (time, load, cost) are better or equal
- At least one resource consumption is strictly better

```python
def dominate(self, another, forward: bool):
    if forward and self.path_denoted_by_names[-1] != another.path_denoted_by_names[-1]:
        return False
    
    if (self.cumulative_duration <= another.cumulative_duration and
        self.cumulative_travel_cost <= another.cumulative_travel_cost and
        self.cumulative_demand <= another.cumulative_demand and
        self.num_visited_nodes <= another.num_visited_nodes):
        
        if (self.cumulative_duration < another.cumulative_duration or
            self.cumulative_travel_cost < another.cumulative_travel_cost or
            self.cumulative_demand < another.cumulative_demand or
            self.num_visited_nodes < another.num_visited_nodes):
            return True
    
    return False
```

The `EFF` (Efficient Frontier Function) method applies dominance rules to a set of labels to eliminate suboptimal ones.

Sources: [rlsolver/methods/VRPTW_algs/Label.py:94-126](), [rlsolver/methods/VRPTW_algs/Label.py:129-158]()

### 2. Column Generation

Column Generation is an optimization technique for solving large-scale linear programming problems, particularly effective for VRPTW.

```mermaid
flowchart TD
    InitRoutes["Initial Feasible Routes"] --> RMP["Restricted Master Problem\n(Linear Programming)"]
    RMP --> |"solve"| DualValues["Dual Values"]
    DualValues --> |"update edge costs"| Pricing["Pricing Problem\n(ESPPRC)"]
    Pricing --> |"find routes with negative reduced cost"| NewRoutes["New Routes"]
    NewRoutes --> CheckRoutes{"Any New Routes?"}
    CheckRoutes --> |"Yes"| AddRoutes["Add Routes to RMP"]
    AddRoutes --> RMP
    CheckRoutes --> |"No"| IntegerRMP["Solve Integer RMP"]
    IntegerRMP --> FinalSolution["Final Solution"]
```

The process works as follows:
1. Start with an initial set of feasible routes
2. Solve the Restricted Master Problem (RMP) as a linear program
3. Use dual values to update costs in the pricing problem
4. Find new routes with negative reduced cost using ESPPRC
5. Add new routes to the RMP and repeat until no more beneficial routes are found
6. Solve the final problem as an integer program to get the solution

Key functions:
- `run_column_generation`: Main function implementing the column generation process
- `create_restricted_master_problem`: Creates and solves the RMP
- `calc_reduced_cost`: Calculates reduced costs for routes

Sources: [rlsolver/methods/VRPTW_algs/column_generation.py:223-358](), [rlsolver/methods/VRPTW_algs/column_generation.py:109-137](), [rlsolver/methods/VRPTW_algs/column_generation.py:50-57]()

### 3. Impact Heuristic

The Impact Heuristic is a greedy look-ahead algorithm that constructs routes by sequentially inserting customers based on their impact on the solution.

```mermaid
flowchart TD
    InitVehicles["Initialize Empty Vehicles"] --> SelectSeed["Select Seed Customer\n(Furthest from Depot)"]
    SelectSeed --> InsertSeed["Insert Seed into First Route"]
    InsertSeed --> CheckUnrouted{"Any Unrouted\nCustomers?"}
    CheckUnrouted --> |"Yes"| CalcImpact["Calculate Impact of Inserting\nEach Customer into Each Route"]
    CalcImpact --> SelectBest["Select Customer-Route Pair\nwith Minimum Impact"]
    SelectBest --> InsertCustomer["Insert Customer into Route"]
    InsertCustomer --> CheckUnrouted
    CheckUnrouted --> |"No"| FinalRoutes["Final Routes"]
```

The impact is calculated based on:
- IS: Own impact (slack time)
- IU: External impact (effect on other customers)
- IR: Global disturbance (effect on route structure)

The total impact is a weighted sum: Impact = Bs·IS + Be·IU + Br·IR

Key functions:
- `impact_heuristic`: Main function implementing the impact heuristic
- `calc_impact`: Calculates the impact of inserting a customer into a route
- `calc_vehicle_with_min_impact`: Finds the best vehicle for a customer

Sources: [rlsolver/methods/VRPTW_algs/impact_heuristic.py:141-199](), [rlsolver/methods/VRPTW_algs/impact_heuristic.py:99-117](), [rlsolver/methods/VRPTW_algs/impact_heuristic.py:120-129]()

## Implementation and Usage

### Configuration

The solver is configured through the `Config` class in `config.py`, which includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| INSTANCE_NAME | Name of the benchmark instance | "c101" |
| NUM_PURE_CUSTOMERS | Number of customers (excluding depot) | 10 |
| VEHICLE_CAPACITY | Maximum vehicle capacity | 6 |
| ALG | Algorithm selection (impact_heuristic/column_generation) | impact_heuristic |
| ADD_DEST_AS_SAME_ORIG | Whether destination equals origin (depot) | True |
| SORT_BY_CUMULATIVE_TRAVEL_COST | Sort paths by travel cost | False |
| MAX_NUM_ITERATIONS_IN_CG | Maximum iterations for column generation | INF |

Sources: [rlsolver/methods/VRPTW_algs/config.py:16-78]()

### Data Input/Output

Data is read from Solomon benchmark instances and stored in a standardized format:
- `read_data`: Parses raw data from Solomon benchmark files
- `read_data_as_nxdigraph`: Converts data into a NetworkX directed graph
- `write_result`: Writes solution results to output files

```
write_result(filename, alg_name, paths, running_duration, dists, demands, durations)
```

The output includes:
- Algorithm name
- Running time
- Total distance
- Detailed path information including demands and durations

Sources: [rlsolver/methods/VRPTW_algs/util.py:20-60](), [rlsolver/methods/VRPTW_algs/util.py:87-182](), [rlsolver/methods/VRPTW_algs/util.py:195-208]()

### Running the Solver

To solve a VRPTW instance:

1. For Column Generation:
   ```python
   # Configure parameters in config.py
   from rlsolver.methods.VRPTW_algs.column_generation import run_column_generation
   run_column_generation()
   ```

2. For Impact Heuristic:
   ```python
   # Configure parameters in config.py
   from rlsolver.methods.VRPTW_algs.impact_heuristic import run_impact_heuristic
   vehicles, customers, paths, dists = run_impact_heuristic()
   ```

Sources: [rlsolver/methods/VRPTW_algs/column_generation.py:363-365](), [rlsolver/methods/VRPTW_algs/impact_heuristic.py:224-226]()

## Vehicle and Path Management

The solution tracks vehicle routes, timing, and capacity using several key components:

```mermaid
flowchart TD
    subgraph "Path Construction and Verification"
        InsertCustomer["succeed_insert_customer()"] --> |"check feasibility"| CalcTime["calc_arrival_departure_time()"]
        CalcTime --> |"if feasible"| UpdateVehicle["update_use_if_insert3()"]
        CalcTime --> |"if infeasible"| RejectInsertion["clear_if_insert3()"]
        
        UpdateVehicle --> |"add to path"| VehiclePath["path_denoted_by_customers"]
        UpdateVehicle --> |"update timing"| ArrivalTimes["arrival_time_dict"]
        UpdateVehicle --> |"update timing"| DepartureTimes["departure_time_dict"]
    end
    
    subgraph "Path Evaluation"
        VehiclePath --> CalcDist["calc_dists_of_paths()"]
        ArrivalTimes --> CalcDuration["calc_durations_of_paths()"]
        DepartureTimes --> CalcDuration
        VehiclePath --> CalcDemand["calc_demands_of_paths()"]
        
        CalcDist --> TotalDistance["Total Distance"]
        CalcDuration --> TotalDuration["Total Duration"]
        CalcDemand --> TotalDemand["Total Demand"]
    end
```

Key functions for vehicle path management:
- `succeed_insert_customer`: Checks if inserting a customer into a route is feasible
- `update_arrival_departure_time_by_path`: Updates timing information for a complete path
- `calc_dists_of_paths`: Calculates distances for routes
- `calc_demands_of_paths`: Calculates total demand for routes
- `calc_durations_of_paths`: Calculates durations for routes

Sources: [rlsolver/methods/VRPTW_algs/Vehicle.py:87-119](), [rlsolver/methods/VRPTW_algs/Vehicle.py:46-65](), [rlsolver/methods/VRPTW_algs/util.py:313-326](), [rlsolver/methods/VRPTW_algs/util.py:328-335](), [rlsolver/methods/VRPTW_algs/util.py:338-343]()

## Conclusion

The RLSolver for VRPTW provides multiple approaches to solve vehicle routing problems with time windows, offering a balance between solution quality and computational efficiency. The implementation includes exact methods (ESPPRC, Column Generation) and heuristic approaches (Impact Heuristic), making it suitable for research and practical applications in logistics and transportation optimization.

The modular design allows for experimentation with different algorithms and parameter settings, while the standardized data format makes it compatible with well-known benchmark instances.

---

# Page: Graph Optimization

# Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlsolver/data/solomon-instances/c101.txt](rlsolver/data/solomon-instances/c101.txt)
- [rlsolver/data/syn_BA/BA_100_ID0.txt](rlsolver/data/syn_BA/BA_100_ID0.txt)
- [rlsolver/methods/config.py](rlsolver/methods/config.py)
- [rlsolver/methods/genetic_algorithm.py](rlsolver/methods/genetic_algorithm.py)
- [rlsolver/methods/greedy.py](rlsolver/methods/greedy.py)
- [rlsolver/methods/gurobi.py](rlsolver/methods/gurobi.py)
- [rlsolver/methods/tsp_algs/__init__.py](rlsolver/methods/tsp_algs/__init__.py)
- [rlsolver/methods/tsp_algs/christofides.py](rlsolver/methods/tsp_algs/christofides.py)
- [rlsolver/methods/tsp_algs/config.py](rlsolver/methods/tsp_algs/config.py)
- [rlsolver/methods/tsp_algs/ga.py](rlsolver/methods/tsp_algs/ga.py)
- [rlsolver/methods/tsp_algs/gksp.py](rlsolver/methods/tsp_algs/gksp.py)
- [rlsolver/methods/tsp_algs/ins_c.py](rlsolver/methods/tsp_algs/ins_c.py)
- [rlsolver/methods/tsp_algs/ins_f.py](rlsolver/methods/tsp_algs/ins_f.py)
- [rlsolver/methods/tsp_algs/ins_n.py](rlsolver/methods/tsp_algs/ins_n.py)
- [rlsolver/methods/tsp_algs/main.py](rlsolver/methods/tsp_algs/main.py)
- [rlsolver/methods/util.py](rlsolver/methods/util.py)
- [rlsolver/methods/util_evaluator.py](rlsolver/methods/util_evaluator.py)
- [rlsolver/methods/util_generate.py](rlsolver/methods/util_generate.py)
- [rlsolver/methods/util_read_data.py](rlsolver/methods/util_read_data.py)

</details>



## Purpose and Scope

This document covers the Graph Optimization subsystem within ElegantRL, which provides tools for solving various combinatorial optimization problems on graphs. The subsystem implements multiple solution approaches including exact solvers, greedy algorithms, genetic algorithms, and specialized algorithms for specific problem types, such as the Traveling Salesman Problem (TSP). This system serves as both a standalone optimization toolkit and as a foundation for reinforcement learning approaches to combinatorial optimization problems.

For information about reinforcement learning agent implementations used with these problems, see [Algorithms](#3).

## Problem Types and Configuration

The Graph Optimization subsystem supports a variety of combinatorial optimization problems defined in the `Problem` enum:

```mermaid
graph TD
    subgraph "Graph-Based Problems"
        MC["MaxCut"] 
        GP["Graph Partitioning"]
        MVC["Minimum Vertex Cover"]
        MIS["Maximum Independent Set"] 
        GC["Graph Coloring"]
        TSP["Traveling Salesman Problem"]
    end
    
    subgraph "Other Combinatorial Problems"
        KP["Knapsack Problem"]
        SC["Set Cover"]
        NP["Number Partitioning"]
        BILP["Binary Integer Linear Programming"]
    end
    
    MC --- GP
    MVC --- MIS
    MIS --- GC
```

The problem type is configured in the `config.py` file:

```python
@unique
class Problem(Enum):
    maxcut = "maxcut"
    graph_partitioning = "graph_partitioning"
    minimum_vertex_cover = "minimum_vertex_cover"
    number_partitioning = "number_partitioning"
    bilp = "bilp"
    maximum_independent_set = "maximum_independent_set"
    knapsack = "knapsack"
    set_cover = "set_cover"
    graph_coloring = "graph_coloring"
    tsp = "tsp"
```

The system also supports different graph types through the `GraphType` enum:

```python
@unique
class GraphType(Enum):
    BA: str = "BA"  # "barabasi_albert"
    ER: str = "ER"  # "erdos_renyi"
    PL: str = "PL"  # "powerlaw"
```

Sources: [rlsolver/methods/config.py:7-59]()

## Graph Representation and Handling

### Graph Data Formats

Graphs can be represented in multiple formats:

1. **NetworkX Graphs**: Used for algorithm processing and visualization
2. **Adjacency Matrices**: Dense representation for mathematical operations
3. **Weight Matrices**: Sparse representation for efficient storage
4. **Graph Lists**: List of edge tuples `(node1, node2, weight)`

### Graph Loading and Transformation

The system provides utilities for reading graphs from files and converting between formats:

```mermaid
flowchart LR
    subgraph "Input Formats"
        TXTFile["Text File (.txt)"]
    end
    
    subgraph "Internal Representations"
        NXGraph["NetworkX Graph"]
        AdjMatrix["Adjacency Matrix"]
        WeightMatrix["Weight Matrix"]
        GraphList["Graph List"]
    end
    
    TXTFile --> |"read_nxgraph()"| NXGraph
    TXTFile --> |"read_graphlist()"| GraphList
    
    NXGraph <--> |"transfer_nxgraph_to_adjacencymatrix()"| AdjMatrix
    NXGraph <--> |"transfer_nxgraph_to_weightmatrix()"| WeightMatrix
    GraphList <--> |"build_adjacency_matrix()"| AdjMatrix
    
    style NXGraph fill:white,stroke:black
    style AdjMatrix fill:white,stroke:black
    style WeightMatrix fill:white,stroke:black
    style GraphList fill:white,stroke:black
    style TXTFile fill:white,stroke:black
```

Key functions for graph handling include:

- `read_nxgraph`: Load a graph from a text file into a NetworkX graph
- `transfer_nxgraph_to_adjacencymatrix`: Convert NetworkX graph to a NumPy adjacency matrix
- `transfer_nxgraph_to_weightmatrix`: Convert NetworkX graph to a weight matrix

Sources: [rlsolver/methods/util_read_data.py:27-46](), [rlsolver/methods/util.py:35-65]()

### Graph Generation

For testing and experimentation, the system can generate synthetic graphs:

- `generate_graph`: Generate a random graph of specified type (BA, ER, PL)
- `generate_write_adjacencymatrix_and_nxgraph`: Generate a graph and write to file
- `generate_write_distribution`: Generate a set of graphs with different parameters

Sources: [rlsolver/methods/util_generate.py:25-45](), [rlsolver/methods/util_generate.py:50-149]()

## Optimization Algorithms

### Exact Solver (Gurobi)

The system integrates with the Gurobi optimizer for finding exact solutions to graph optimization problems.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Run as "run_using_gurobi()"
    participant Model as "Gurobi Model"
    participant CB as "mycallback_write()"
    participant Result as "write_result_gurobi()"
    
    Client->>Run: filename, time_limit
    Run->>Run: read_nxgraph(filename)
    Run->>Model: Create model with problem formulation
    
    alt MILP formulation
        Run->>Model: Set up constraints
    else QUBO formulation
        Run->>Model: Set up quadratic objective
    end
    
    Run->>Model: Set time limit
    Run->>Model: model.optimize()
    
    alt With callback
        Model->>CB: Call during optimization
        CB->>Result: Write intermediate results
    end
    
    Model->>Run: Return solution
    Run->>Result: Write final results
    Run->>Client: Return solution vector
```

The function `run_using_gurobi` in `gurobi.py` implements different mathematical formulations for each problem type:

- MaxCut: Either MILP with binary variables or QUBO formulation
- Graph Partitioning: Either MILP with constraints or QUBO with penalty terms
- Minimum Vertex Cover: Either MILP with edge constraints or QUBO
- Maximum Independent Set: Either MILP with edge constraints or QUBO
- TSP: Either MILP with subtour elimination or QUBO formulation
- Knapsack: Either MILP with capacity constraint or QUBO
- Set Cover: Either MILP with coverage constraints or QUBO

The implementation also supports:
- Setting time limits for the solver
- Saving intermediate results via callbacks
- Extracting and formatting solutions

Sources: [rlsolver/methods/gurobi.py:259-586]()

### Greedy Algorithms

The system implements greedy algorithms for different problem types:

```mermaid
graph TD
    subgraph "Greedy Algorithms"
        GM["greedy_maxcut()"]
        GGP["greedy_graph_partitioning()"]
        GMVC["greedy_minimum_vertex_cover()"]
        GMIS["greedy_maximum_independent_set()"]
        GSC["greedy_set_cover()"]
        GGC["greedy_graph_coloring()"]
    end
    
    Graph["Input Graph"] --> GM
    Graph --> GGP
    Graph --> GMVC
    Graph --> GMIS
    
    Elements["Elements and Sets"] --> GSC
    
    Graph --> GGC
    
    GM --> Results["Solution & Objective Value"]
    GGP --> Results
    GMVC --> Results
    GMIS --> Results
    GSC --> Results
    GGC --> Results
    
    style GM fill:white,stroke:black
    style GGP fill:white,stroke:black
    style GMVC fill:white,stroke:black
    style GMIS fill:white,stroke:black
    style GSC fill:white,stroke:black
    style GGC fill:white,stroke:black
```

Each greedy algorithm uses a different strategy:

- `greedy_maxcut`: Iteratively flip nodes to maximize cut value
- `greedy_graph_partitioning`: Swap nodes between partitions to minimize cross-edges
- `greedy_minimum_vertex_cover`: Select highest-degree nodes first
- `greedy_maximum_independent_set`: Select lowest-degree nodes that maintain independence
- `greedy_set_cover`: Select sets that cover the most uncovered elements
- `greedy_graph_coloring`: Assign colors using a first-fit approach

Sources: [rlsolver/methods/greedy.py:34-315]()

### Genetic Algorithm

The system includes a genetic algorithm implementation specifically designed for the MaxCut problem, combined with a tabu search for local improvement:

```mermaid
flowchart TD
    subgraph "Genetic Algorithm"
        direction TB
        Init["generate_random_population()"]
        Tabu["tabu_search()"]
        Cross["cross_over()"]
        
        Init --> |"Initial population"| MainLoop["genetic_maxcut()"]
        MainLoop --> |"Parent selection"| Cross
        Cross --> |"Child solution"| Tabu
        Tabu --> |"Improved solution"| MainLoop
    end
    
    Graph["Input Graph"] --> Init
    MainLoop --> |"Best solution"| Result["Solution & Objective"]
    
    style Init fill:white,stroke:black
    style Tabu fill:white,stroke:black
    style Cross fill:white,stroke:black
    style MainLoop fill:white,stroke:black
```

Key components of the genetic algorithm:
- Population initialization with random solutions
- Tabu search for local improvement of solutions
- Crossover operation that combines parent solutions
- Selection mechanism that keeps the best solutions

Sources: [rlsolver/methods/genetic_algorithm.py:37-248]()

### TSP-Specific Algorithms

The TSP problem has a dedicated directory (`tsp_algs`) with specialized algorithms:

1. **Christofides Algorithm**: A 1.5-approximation algorithm for metric TSP
2. **Insertion Heuristics**: 
   - Cheapest Insertion
   - Nearest Insertion
   - Farthest Insertion
3. **Local Search**: 
   - 2-opt Local Search
   - 3-opt Local Search
4. **Metaheuristics**:
   - Genetic Algorithm for TSP
   - Simulated Annealing
   - Tabu Search
5. **Other Algorithms**:
   - Greedy Karp-Steele Patching
   - Nearest Neighbor

The `main.py` file provides a unified interface to run and compare these algorithms.

Sources: [rlsolver/methods/tsp_algs/main.py:39-94](), [rlsolver/methods/tsp_algs/christofides.py](), [rlsolver/methods/tsp_algs/ga.py](), [rlsolver/methods/tsp_algs/gksp.py]()

## Utility Functions and Tools

### Objective Functions

The system includes functions for evaluating solution quality for each problem type:

- `obj_maxcut`: Calculate the cut value of a MaxCut solution
- `obj_graph_partitioning`: Calculate the edge count between partitions
- `obj_minimum_vertex_cover`: Check if all edges are covered and count nodes
- `obj_maximum_independent_set`: Check if the set is independent and count nodes
- `obj_set_cover`: Calculate how many elements are covered

### Results Handling

Functions for saving and analyzing results:

- `write_graph_result`: Write solution results to a file
- `calc_avg_std_of_objs`: Calculate statistics across multiple runs
- `plot_fig`: Visualize algorithm progress

### Encoding and Evaluation

For reinforcement learning integration, the system includes utilities for encoding solutions:

- `EncoderBase64`: Encode binary solutions as compact strings
- `Evaluator`: Track and evaluate solutions during optimization

Sources: [rlsolver/methods/util_evaluator.py:22-50](), [rlsolver/methods/util_evaluator.py:68-151]()

## Integration with Reinforcement Learning

While the files provided focus on traditional optimization methods, the system is designed to integrate with ElegantRL's reinforcement learning framework. The expected integration includes:

```mermaid
flowchart LR
    subgraph "Graph Optimization Subsystem"
        GO["Graph Problem Definition"]
        GS["Solution Evaluation"]
        GU["Graph Utilities"]
    end
    
    subgraph "RL Framework"
        AS["Agent State"]
        AA["Agent Action"]
        AR["Agent Reward"]
        AP["Agent Policy"]
    end
    
    GO --> |"State Space"| AS
    GS --> |"Calculate Reward"| AR
    AP --> |"Generate Solution"| GS
    GU --> |"Graph Operations"| GO
    
    style GO fill:white,stroke:black
    style GS fill:white,stroke:black
    style GU fill:white,stroke:black
    style AS fill:white,stroke:black
    style AA fill:white,stroke:black
    style AR fill:white,stroke:black
    style AP fill:white,stroke:black
```

The integration likely involves:

1. Defining graph states as input to RL agents
2. Using solution quality as reward signals
3. Representing RL agent actions as solution modifications
4. Comparing RL-based solutions against traditional methods

## Example Usage Workflows

### Running Gurobi on a Single Instance

```python
from rlsolver.methods.gurobi import run_using_gurobi
from rlsolver.methods.config import Problem

# Set the problem type
PROBLEM = Problem.maxcut

# Run Gurobi solver on a graph file
filename = '../data/syn_BA/BA_100_ID0.txt'
time_limit = 3600  # 1 hour
solution = run_using_gurobi(filename, time_limit=time_limit)
```

### Running Greedy Algorithm on Multiple Instances

```python
from rlsolver.methods.greedy import greedy_maxcut, run_greedy_over_multiple_files
from rlsolver.methods.config import Problem

# Set the problem type
PROBLEM = Problem.maxcut

# Define parameters
directory_data = '../data/syn_BA'
prefixes = ['BA_100_']

# Run greedy algorithm over multiple files
results = run_greedy_over_multiple_files(
    greedy_maxcut, "greedy", None, directory_data, prefixes)
```

### Running TSP Algorithms

```python
from rlsolver.methods.tsp_algs.main import run_one_instance
from rlsolver.methods.tsp_algs.config import Alg, PARAMETERS

# Set the TSP algorithm
ALG = Alg.christofides_algorithm

# Run on a TSP instance
file_name = '../data/tsplib/berlin52.tsp'
run_one_instance(file_name)
```

Sources: [rlsolver/methods/gurobi.py:606-634](), [rlsolver/methods/greedy.py:342-426](), [rlsolver/methods/tsp_algs/main.py:98-123]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/intro.rst](docs/source/helloworld/intro.rst)
- [examples/tutorial_Hopper-v3.py](examples/tutorial_Hopper-v3.py)
- [examples/tutorial_LunarLanderContinous-v2.py](examples/tutorial_LunarLanderContinous-v2.py)
- [tutorial_BipedalWalker_v3.ipynb](tutorial_BipedalWalker_v3.ipynb)
- [tutorial_LunarLanderContinuous_v2.ipynb](tutorial_LunarLanderContinuous_v2.ipynb)
- [tutorial_helloworld_DQN_DDPG_PPO.ipynb](tutorial_helloworld_DQN_DDPG_PPO.ipynb)

</details>



## Introduction

This page provides a guide to the tutorials and examples included with ElegantRL, designed to help users quickly understand the library and implement reinforcement learning algorithms. These materials demonstrate how to use ElegantRL's components for training RL agents across various environments, from simple classic control problems to more complex locomotion tasks.

For information about specific algorithms implemented in ElegantRL, see [Algorithms](#3). For details on the training system architecture, see [Training System](#4).

## Overview of Available Materials

ElegantRL provides several types of learning resources:

1. **ElegantRL-HelloWorld** - A simplified version of the codebase designed for beginners
2. **Jupyter Notebooks** - Interactive tutorials for various environments and algorithms
3. **Python Script Examples** - Standalone scripts demonstrating agent training
4. **Documentation** - Explanatory text and code comments

```mermaid
flowchart LR
    subgraph "Learning Resources"
        direction TB
        HelloWorld["ElegantRL-HelloWorld"]
        Notebooks["Tutorial Notebooks"]
        Scripts["Example Scripts"]
    end

    subgraph "Environments"
        direction TB
        Classic["Classic Control\n- CartPole\n- Pendulum"]
        Locomotion["Locomotion Tasks\n- BipedalWalker\n- LunarLander\n- Hopper"]
    end
    
    subgraph "Algorithms"
        direction TB
        ValueBased["Value-Based\n- DQN"]
        PolicyGradient["Policy Gradient\n- PPO"]
        ActorCritic["Actor-Critic\n- DDPG\n- SAC"]
    end

    HelloWorld --> Classic
    HelloWorld --> ValueBased
    HelloWorld --> PolicyGradient
    HelloWorld --> ActorCritic
    
    Notebooks --> Locomotion
    Notebooks --> ActorCritic
    Notebooks --> PolicyGradient
    
    Scripts --> Locomotion
    Scripts --> ActorCritic
```

Sources: [docs/source/helloworld/intro.rst:1-113](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:17-31]().

## ElegantRL-HelloWorld

The HelloWorld tutorial is a simplified version of ElegantRL designed for beginners. It retains the same architecture as the full library but with fewer dependencies and simpler implementations.

### Structure and Concept

The HelloWorld tutorial follows the "Net-Agent-Env-Run" structure that is central to ElegantRL's design:

```mermaid
flowchart TB
    subgraph "ElegantRL-HelloWorld Files"
        direction TB
        net["net.py\n(Neural Networks)"] 
        agent["agent.py\n(RL Algorithms)"]
        env["erl_env.py\n(Environment Wrappers)"]
        run["run.py\n(Training Process)"]
        demo["demo.py\n(Example Tasks)"]
    end
    
    net --> agent
    agent --> run
    env --> run
    run --> demo
    
    subgraph "Agent Training Loop"
        direction TB
        initialize["Initialize\n- Environment\n- Agent\n- Buffer\n- Evaluator"]
        explore["Agent explores\nenvironment"]
        store["Store transitions\nin buffer"]
        update["Update agent\nnetworks"]
        evaluate["Evaluate and\nsave model"]
    end
    
    run -.-|"implements"| initialize
    initialize --> explore
    explore --> store
    store --> update
    update --> evaluate
    evaluate -->|"loop until\nconditions met"| explore
```

Sources: [docs/source/helloworld/intro.rst:10-27](). [docs/source/helloworld/intro.rst:47-76]().

### Key Components

1. **net.py** - Contains neural network architectures:
   - Q-Networks for value-based methods
   - Actor networks for policy-based methods
   - Critic networks for value estimation

2. **agent.py** - Implements RL algorithms:
   - DQN for discrete action spaces
   - SAC and PPO for continuous action spaces
   - ReplayBuffer for storing experiences

3. **erl_env.py** - Provides environment wrappers for OpenAI Gym environments

4. **run.py** - Contains the training loop and evaluation functions

5. **demo.py** - Demonstrates usage with different combinations:
   - Discrete action + off-policy algorithm
   - Discrete action + on-policy algorithm
   - Continuous action + off-policy algorithm
   - Continuous action + on-policy algorithm

Sources: [docs/source/helloworld/intro.rst:20-76](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:87-105]().

### Running the HelloWorld Examples

The HelloWorld tutorial recommends following a specific learning path:
1. Start with DQN (discrete action space)
2. Progress to DDPG (continuous action space)
3. Advance to PPO (state-of-the-art on-policy algorithm)

The tutorial includes examples for environments like:
- CartPole (discrete)
- LunarLander (discrete)
- Pendulum (continuous)
- BipedalWalker (continuous)

```mermaid
graph TD
    subgraph "Learning Path"
        direction LR
        DQN["DQN\n(Value-Based)"] --> DDPG["DDPG\n(Off-Policy Actor-Critic)"] --> PPO["PPO\n(On-Policy Actor-Critic)"]
    end
    
    subgraph "Environment Complexity"
        direction TB
        CartPole["CartPole\n(Discrete, Simple)"]
        Pendulum["Pendulum\n(Continuous, Simple)"]
        LunarLander["LunarLander\n(Complex)"]
        BipedalWalker["BipedalWalker\n(Complex)"]
    end
    
    DQN --> CartPole
    DQN --> LunarLander
    DDPG --> Pendulum
    PPO --> BipedalWalker
    
    subgraph "Agent Configuration"
        direction TB
        ConfigArgs["Arguments Class\n- agent_class\n- env_func\n- env_args"]
        RewardShaping["Reward Shaping\n- reward_scale\n- gamma"]
        NetworkConfig["Network Configuration\n- net_dim\n- batch_size"]
        TrainingParams["Training Parameters\n- target_step\n- break_step"]
    end
    
    ConfigArgs --> RewardShaping
    ConfigArgs --> NetworkConfig
    ConfigArgs --> TrainingParams
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:22-30](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:169-173](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:327-336]().

## Environment Examples

ElegantRL provides examples for a variety of environments, with dedicated tutorials for popular benchmark tasks.

### Classic Control

The classic control environments are simpler and ideal for beginners:

1. **CartPole-v0/v1**
   - Discrete action space
   - Balancing task 
   - Used with DQN in HelloWorld

2. **Pendulum-v0/v1**
   - Continuous action space
   - Control task
   - Used with DDPG in HelloWorld

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:169-185](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:532-535]().

### Locomotion Tasks

More complex environments for testing advanced algorithms:

1. **LunarLander (Continuous and Discrete versions)**
   - Landing task with physics
   - 8-dimensional state space, 2-dimensional (continuous) or 4 options (discrete) action space
   - Works well with SAC (continuous) or DQN (discrete)

2. **BipedalWalker-v3**
   - Bipedal locomotion task
   - 24-dimensional state space, 4-dimensional action space
   - Works well with PPO or SAC

3. **Hopper-v3**
   - MuJoCo-based hopping robot
   - Higher dimensional control task
   - Works well with PPO

Sources: [tutorial_LunarLanderContinuous_v2.ipynb:32-34](). [tutorial_BipedalWalker_v3.ipynb:32-34](). [examples/tutorial_Hopper-v3.py:6-8]().

### Environment Configuration

When setting up an environment for training, you need to specify:

1. The environment creation function (`env_func`, typically `gym.make`)
2. Environment arguments (`env_args`) containing:
   - Environment name
   - State dimension
   - Action dimension
   - Whether actions are discrete
   - Maximum steps per episode
   - Target return (for evaluation)

```python
# Example of environment configuration
env_func = gym.make
env_args = {
    "env_num": 1,  # Number of parallel environments
    "env_name": "LunarLanderContinuous-v2",
    "max_step": 1000,
    "state_dim": 8,
    "action_dim": 2,
    "if_discrete": False,
    "target_return": 200
}
```

The `get_gym_env_args` utility function can automatically extract these parameters from a gym environment:

```python
from elegantrl.train.config import get_gym_env_args
import gym

env = gym.make("BipedalWalker-v3")
env_args = get_gym_env_args(env, if_print=True)
```

Sources: [examples/tutorial_LunarLanderContinous-v2.py:10-20](). [tutorial_BipedalWalker_v3.ipynb:129-130]().

## Algorithm Examples

ElegantRL provides examples for various RL algorithms across different policy types.

### Value-Based Methods

1. **DQN (Deep Q-Network)**
   - For discrete action spaces
   - Uses Q-networks to learn state-action values
   - Examples for CartPole and LunarLander (discrete)

```python
# Example DQN setup
from elegantrl.agents import AgentDQN
agent_class = AgentDQN
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:189-191]().

### Actor-Critic Methods

1. **DDPG (Deep Deterministic Policy Gradient)**
   - For continuous action spaces
   - Deterministic policy with off-policy learning
   - Examples for Pendulum

```python
# Example DDPG setup
from elegantrl.agents import AgentDDPG
agent_class = AgentDDPG
```

2. **SAC (Soft Actor-Critic) and ModSAC**
   - For continuous action spaces
   - Stochastic policy with entropy regularization
   - Examples for LunarLander (continuous)

```python
# Example ModSAC setup
from elegantrl.agents import AgentModSAC
agent_class = AgentModSAC
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:546-547](). [tutorial_LunarLanderContinuous_v2.ipynb:122-124]().

### Policy Gradient Methods

1. **PPO (Proximal Policy Optimization)**
   - On-policy learning with clipped objective
   - Examples for BipedalWalker and Hopper

```python
# Example PPO setup
from elegantrl.agents import AgentPPO
agent_class = AgentPPO
```

Sources: [examples/tutorial_Hopper-v3.py:2-3](). [tutorial_BipedalWalker_v3.ipynb:85-86]().

### Training Configuration

All algorithm examples follow a common pattern for configuration:

```mermaid
flowchart TB
    subgraph "Training Configuration Flow"
        direction TB
        EnvSetup["1. Environment Setup\nSpecify environment parameters"]
        AgentSelect["2. Agent Selection\nChoose RL algorithm"]
        ConfigArgs["3. Training Arguments\nCreate Arguments/Config object"]
        HyperParams["4. Hyperparameters\nSet learning parameters"]
        Train["5. Training\nCall train_agent function"]
        Evaluate["6. Evaluation\nTest trained agent"]
    end
    
    EnvSetup --> AgentSelect
    AgentSelect --> ConfigArgs
    ConfigArgs --> HyperParams
    HyperParams --> Train
    Train --> Evaluate
    
    subgraph "Key Configuration Parameters"
        direction TB
        RewardParams["Reward Parameters\n- reward_scale\n- gamma (discount factor)"]
        NetworkParams["Network Parameters\n- net_dim (network width)\n- num_layer (network depth)"]
        TrainingParams["Training Process\n- target_step\n- batch_size\n- repeat_times\n- buffer_size"]
        EvalParams["Evaluation\n- eval_gap\n- eval_times\n- break_step"]
    end
    
    HyperParams --> RewardParams
    HyperParams --> NetworkParams
    HyperParams --> TrainingParams
    HyperParams --> EvalParams
```

Sources: [examples/tutorial_Hopper-v3.py:11-18](). [tutorial_LunarLanderContinuous_v2.ipynb:223-226](). [tutorial_BipedalWalker_v3.ipynb:186-189]().

## Running Examples

ElegantRL provides examples in two formats:

### Jupyter Notebooks

Interactive tutorials with explanations:
- `tutorial_helloworld_DQN_DDPG_PPO.ipynb`
- `tutorial_LunarLanderContinuous_v2.ipynb`
- `tutorial_BipedalWalker_v3.ipynb`

These notebooks can be run in local Jupyter environments or through Google Colab (links provided in the notebooks).

### Python Scripts

Standalone execution scripts in the `examples/` directory:
- `examples/tutorial_Hopper-v3.py`
- `examples/tutorial_LunarLanderContinous-v2.py`

To run these examples, simply execute:

```bash
python examples/tutorial_Hopper-v3.py
```

The training process output typically shows:
- Total environment steps
- Average rewards (avgR)
- Standard deviation of rewards (stdR)
- Average steps per episode (avgS)
- Objective/loss functions for Critic (objC) and Actor (objA)

Sources: [examples/tutorial_Hopper-v3.py:25-25](). [tutorial_LunarLanderContinuous_v2.ipynb:291-291](). [tutorial_BipedalWalker_v3.ipynb:261-261]().

## Summary of Available Examples

| Environment | Action Space | Recommended Algorithms | Tutorial File |
|-------------|--------------|------------------------|---------------|
| CartPole-v0/v1 | Discrete | DQN | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| LunarLander-v2 | Discrete | DQN | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| Pendulum-v0/v1 | Continuous | DDPG | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| LunarLanderContinuous-v2 | Continuous | ModSAC | `tutorial_LunarLanderContinuous_v2.ipynb` |
| BipedalWalker-v3 | Continuous | PPO | `tutorial_BipedalWalker_v3.ipynb` |
| Hopper-v3 | Continuous | PPO | `examples/tutorial_Hopper-v3.py` |

By working through these tutorials and examples, users can gain practical experience with ElegantRL's implementation of various reinforcement learning algorithms and understand how to apply them to different environments.

Sources: [docs/source/helloworld/intro.rst:103-113](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:327-336]().

---

# Page: ElegantRL-HelloWorld

# ElegantRL-HelloWorld

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/agent.rst](docs/source/helloworld/agent.rst)
- [docs/source/helloworld/env.rst](docs/source/helloworld/env.rst)
- [docs/source/helloworld/intro.rst](docs/source/helloworld/intro.rst)
- [docs/source/helloworld/net.rst](docs/source/helloworld/net.rst)
- [tutorial_helloworld_DQN_DDPG_PPO.ipynb](tutorial_helloworld_DQN_DDPG_PPO.ipynb)

</details>



ElegantRL-HelloWorld is a simplified, beginner-friendly version of ElegantRL designed to help users quickly understand and implement deep reinforcement learning (DRL) algorithms. It maintains a consistent structure with the full ElegantRL library while reducing code complexity to less than 1,000 lines and minimizing dependencies to only PyTorch and Gym.

For more comprehensive features and advanced algorithms, see the complete [ElegantRL library](#1).

## File Structure: "Net-Agent-Env-Run" Paradigm

ElegantRL-HelloWorld follows a modular "Net-Agent-Env-Run" paradigm that provides a clean separation of concerns:

```mermaid
graph TD
    subgraph "File Structure"
        net["net.py\nNeural Networks"]
        agent["agent.py\nAgent Implementations"]
        env["env.py\nEnvironment Wrappers"]
        run["run.py\nTraining & Evaluation"]
        config["config.py\nConfiguration System"]
        demo["demo.py\nExample Usage"]
    end
    
    config --> run
    run --> agent
    run --> env
    agent --> net
    demo --> run
    demo --> agent
    demo --> env
```

One sentence summary: an agent (`agent.py`) with Actor-Critic networks (`net.py`) is trained (`run.py`) by interacting with an environment (`env.py`).

Sources: [docs/source/helloworld/intro.rst:10-16]()

## Core Components

### Networks (net.py)

The `net.py` file contains three types of neural networks used by different algorithms:

```mermaid
graph TD
    subgraph "Network Classes"
        QNet["QNet\n(For DQN)"]
        
        subgraph "Actor Networks"
            ActorSAC["ActorSAC\n(For SAC)"]
            ActorPPO["ActorPPO\n(For PPO)"]
            ActorDiscretePPO["ActorDiscretePPO\n(For PPO with discrete actions)"]
        end
        
        subgraph "Critic Networks"
            CriticTwin["CriticTwin\n(For SAC)"]
            CriticPPO["CriticPPO\n(For PPO)"]
        end
    end
```

Sources: [docs/source/helloworld/net.rst](), [docs/source/helloworld/intro.rst:20-30]()

### Agents (agent.py)

The `agent.py` file implements RL algorithms focusing on three primary agent types:

```mermaid
graph TD
    AgentBase["AgentBase"] --> AgentDQN["AgentDQN\n(Discrete action space)"]
    AgentBase --> AgentSAC["AgentSAC\n(Continuous action space)"]
    AgentBase --> AgentPPO["AgentPPO\n(Continuous action space)"]
    AgentBase --> AgentDiscretePPO["AgentDiscretePPO\n(Discrete action space)"]
    
    ReplayBuffer["ReplayBuffer\n(Stores transitions)"]
    AgentDQN --> ReplayBuffer
    AgentSAC --> ReplayBuffer
```

The file also contains the `ReplayBuffer` class which stores transition data (state, action, reward, next_state, done) for off-policy algorithms.

Sources: [docs/source/helloworld/agent.rst](), [docs/source/helloworld/intro.rst:31-38]()

### Environment (env.py)

The `env.py` file contains a wrapper class that preprocesses Gym-styled environments and utility functions:

- `get_gym_env_args`: Extracts parameters from a Gym environment
- `kwargs_filter`: Filters keyword arguments
- `build_env`: Creates environment instances
- `PendulumEnv`: A custom wrapper for the Pendulum environment that normalizes actions

Sources: [docs/source/helloworld/env.rst](), [docs/source/helloworld/intro.rst:40-46]()

### Training System (run.py)

The `run.py` file contains the core training and evaluation functions:

```mermaid
flowchart TD
    subgraph "Training Process"
        direction TB
        
        Initialize["Initialize\n- agent\n- environment\n- evaluator\n- replay buffer"]
        
        Train["train_and_evaluate"]
        
        Train --> Initialize
        
        Initialize --> TrainLoop["Training Loop"]
        
        TrainLoop --> Explore["agent.explore_env()\nAgent explores environment"]
        Explore --> StoreExp["Store experiences in buffer"]
        StoreExp --> UpdateNet["agent.update_net()\nUpdate network parameters"]
        UpdateNet --> Evaluate["evaluator.evaluate_save()\nEvaluate and save model"]
        Evaluate --> CheckTermination["Check termination conditions"]
        CheckTermination -->|"Continue"| Explore
        CheckTermination -->|"Target score achieved\nor max steps reached"| End["End Training"]
    end
```

Sources: [docs/source/helloworld/intro.rst:47-76]()

## Algorithm-Specific Implementations

ElegantRL-HelloWorld focuses on three representative DRL algorithms:

```mermaid
graph TD
    subgraph "DQN (Discrete Action)"
        AgentDQN["AgentDQN"] -->|"uses"| QNet["QNet"]
        DQNProcess["1. Select action using ε-greedy\n2. Store (s,a,r,s',d) in buffer\n3. Sample batch from buffer\n4. Update Q-network"]
        AgentDQN --- DQNProcess
    end
    
    subgraph "SAC (Continuous Action)"
        AgentSAC["AgentSAC"] -->|"uses"| ActorSAC["ActorSAC"]
        AgentSAC -->|"uses"| CriticTwin["CriticTwin"]
        SACProcess["1. Sample action from stochastic policy\n2. Store (s,a,r,s',d) in buffer\n3. Sample batch from buffer\n4. Update actor and critic networks"]
        AgentSAC --- SACProcess
    end
    
    subgraph "PPO (On-policy)"
        AgentPPO["AgentPPO"] -->|"uses"| ActorPPO["ActorPPO"]
        AgentPPO -->|"uses"| CriticPPO["CriticPPO"]
        PPOProcess["1. Collect trajectories with policy\n2. Compute advantages\n3. Update policy multiple times\n   with clipped objective"]
        AgentPPO --- PPOProcess
    end
```

Sources: [docs/source/helloworld/agent.rst](), [docs/source/helloworld/net.rst](), [tutorial_helloworld_DQN_DDPG_PPO.ipynb]()

## Configuration System

The `config.py` file contains the `Arguments` class which centralizes all hyperparameters for training:

```mermaid
graph TD
    subgraph "Arguments Class"
        EnvArgs["Environment Arguments\n- env_num\n- env_name\n- max_step\n- state_dim\n- action_dim\n- if_discrete"]
        
        RewardArgs["Reward Arguments\n- reward_scale\n- gamma"]
        
        NetworkArgs["Network Arguments\n- net_dim\n- num_layer\n- batch_size\n- target_step\n- repeat_times"]
        
        EvalArgs["Evaluation Arguments\n- eval_gap\n- eval_times\n- break_step"]
        
        HardwareArgs["Hardware Arguments\n- learner_gpus"]
    end
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:171-184]()

## Demo Examples

The `demo.py` file provides four demo functions for different combinations of action spaces and algorithm types:

| Demo Function | Action Space | Algorithm Type | Example Environment |
|---------------|--------------|----------------|---------------------|
| `demo_discrete_action_off_policy()` | Discrete | Off-policy | CartPole-v0, LunarLander-v2 |
| `demo_discrete_action_on_policy()` | Discrete | On-policy | CartPole-v0 |
| `demo_continuous_action_off_policy()` | Continuous | Off-policy | Pendulum-v0 |
| `demo_continuous_action_on_policy()` | Continuous | On-policy | Pendulum-v0, LunarLanderContinuous-v2, BipedalWalker-v3 |

To run a specific demo, select the environment ID and uncomment the corresponding function:

```python
if __name__ == '__main__':
    ENV_ID = 3  # Choose environment 
    # demo_continuous_action_off_policy()
    demo_continuous_action_on_policy()
    # demo_discrete_action_off_policy()
    # demo_discrete_action_on_policy()
```

Sources: [docs/source/helloworld/intro.rst:77-113](), [tutorial_helloworld_DQN_DDPG_PPO.ipynb:87-104]()

## Training Example: DQN on CartPole

Here's how to train a DQN agent on the CartPole environment:

1. **Import necessary components**:
```python
from elegantrl_helloworld.agent import AgentDQN
from elegantrl_helloworld.run import train_agent, evaluate_agent
from elegantrl_helloworld.env import get_gym_env_args
from elegantrl_helloworld.config import Arguments
```

2. **Set up the environment and agent**:
```python
import gym
env_name = "CartPole-v0"
env = gym.make(env_name)
env_func = gym.make
env_args = get_gym_env_args(env)

agent_class = AgentDQN
args = Arguments(agent_class, env_func, env_args)
```

3. **Configure training parameters**:
```python
# Reward shaping
args.reward_scale = 2 ** 0
args.gamma = 0.97

# Network parameters
args.target_step = args.max_step * 2
args.net_dim = 2 ** 7
args.batch_size = 2 ** 7

# Exploration parameters
args.explore_rate = 0.25

# Evaluation parameters
args.eval_gap = 2 ** 5
args.eval_times = 2 ** 3
args.break_step = int(8e4)
```

4. **Start training and evaluation**:
```python
args.learner_gpus = -1  # Use CPU
train_agent(args)
evaluate_agent(args)
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:187-240]()

## Summary

ElegantRL-HelloWorld provides a simplified yet comprehensive introduction to deep reinforcement learning using a consistent "Net-Agent-Env-Run" paradigm. It implements three representative algorithms (DQN, SAC, PPO) and includes examples for both discrete and continuous action spaces.

This tutorial version helps beginners understand the core concepts of reinforcement learning and the structure of the ElegantRL library without overwhelming complexity, serving as an excellent starting point before moving to the full ElegantRL library.

Sources: [docs/source/helloworld/intro.rst:111-113]()

---

# Page: Environment Examples

# Environment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)
- [examples/tutorial_Hopper-v3.py](examples/tutorial_Hopper-v3.py)
- [examples/tutorial_LunarLanderContinous-v2.py](examples/tutorial_LunarLanderContinous-v2.py)
- [tutorial_BipedalWalker_v3.ipynb](tutorial_BipedalWalker_v3.ipynb)
- [tutorial_LunarLanderContinuous_v2.ipynb](tutorial_LunarLanderContinuous_v2.ipynb)

</details>



This page provides a comprehensive guide to using different environments with ElegantRL. It covers standard OpenAI Gym environments as well as GPU-accelerated environments like NVIDIA Isaac Gym. Each example demonstrates how to configure, train, and evaluate agents in these environments using ElegantRL's training infrastructure. For algorithm-specific examples, see [Algorithm Examples](#7.3).

## Environment Types Overview

ElegantRL supports various environment types, from standard OpenAI Gym environments to specialized GPU-accelerated environments. The following diagram illustrates the relationship between these environment types:

```mermaid
flowchart TD
    subgraph "Environment Types in ElegantRL"
        StandardEnv["Standard Environments\n(OpenAI Gym)"]
        VectorizedEnv["Vectorized Environments\n(Parallel Simulation)"]
        GPUAccelEnv["GPU-Accelerated Environments\n(Isaac Gym)"]
        CustomEnv["Custom Environments"]
    end
    
    StandardEnv --> |"Examples"| Gym["LunarLander\nBipedalWalker\nHopper"]
    GPUAccelEnv --> |"Examples"| IsaacGym["Ant\nHumanoid"]
    VectorizedEnv --> |"Examples"| VecEnvs["IsaacVecEnv\nChasingVecEnv"]
    CustomEnv --> |"Can be implemented as"| VectorizedEnv
    CustomEnv --> |"Can be implemented as"| StandardEnv
    
    subgraph "Training Methods"
        SingleProcess["Single-Process Training"]
        MultiProcess["Multi-Process Training"]
        MultiGPU["Multi-GPU Training"]
        Tournament["Tournament-based Training"]
    end
    
    Gym --> SingleProcess
    Gym --> MultiProcess
    IsaacGym --> MultiGPU
    IsaacGym --> Tournament
    VecEnvs --> MultiProcess
    VecEnvs --> MultiGPU
```

Sources: [docs/source/tutorial/LunarLanderContinuous-v2.rst](). [docs/source/tutorial/BipedalWalker-v3.rst](). [docs/source/tutorial/isaacgym.rst](). [docs/source/tutorial/Creating_VecEnv.rst](). [docs/source/tutorial/elegantrl-podracer.rst]().

## Basic Environment Examples

### LunarLanderContinuous-v2

LunarLanderContinuous-v2 is a robotic control task from OpenAI Gym. The goal is to land a spacecraft on a landing pad. The agent receives rewards for moving toward the pad and penalties for crashing or using excessive fuel.

#### Environment Information

```
{
    'env_name': 'LunarLanderContinuous-v2',
    'max_step': 1000,
    'state_dim': 8,
    'action_dim': 2,
    'if_discrete': False,
    'target_return': 200
}
```

#### Training Workflow

The standard workflow for training an agent in the LunarLanderContinuous-v2 environment follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Config as "Arguments/Config"
    participant Env as "LunarLanderContinuous-v2"
    participant Agent as "AgentModSAC"
    participant Trainer as "train_and_evaluate"
    
    User->>Config: Initialize with environment parameters
    User->>Config: Set hyperparameters (gamma, target_step, etc.)
    Config->>Env: Create environment
    Config->>Agent: Initialize agent
    Config->>Trainer: Pass config
    Trainer->>Agent: Train loop begins
    loop Training
        Agent->>Env: Take action
        Env->>Agent: Return state, reward, done
        Agent->>Agent: Update networks
    end
    Trainer->>User: Return trained agent
```

#### Code Example

To train an agent in LunarLanderContinuous-v2, you can refer to the example in [examples/tutorial_LunarLanderContinous-v2.py:1-28]() or use the provided Jupyter notebook [tutorial_LunarLanderContinuous_v2.ipynb](). The key setup includes:

```python
env_func = gym.make
env_args = {
    "num_envs": 1,
    "env_name": "LunarLanderContinuous-v2",
    "max_step": 1000,
    "state_dim": 8,
    "action_dim": 2,
    "if_discrete": False,
    "target_return": 200,
}
args = Arguments(AgentModSAC, env_func=env_func, env_args=env_args)

# Set hyperparameters
args.target_step = args.max_step
args.gamma = 0.99
args.eval_times = 2**5

# Start training
train_and_evaluate(args)
```

Sources: [docs/source/tutorial/LunarLanderContinuous-v2.rst:4-113](). [examples/tutorial_LunarLanderContinous-v2.py:1-28](). [tutorial_LunarLanderContinuous_v2.ipynb:1-337]().

### BipedalWalker-v3

BipedalWalker-v3 is a challenging continuous control task where a 2D bipedal robot must navigate rough terrain. This environment is considered more difficult than LunarLander and requires more sophisticated policies to solve.

#### Environment Information

```
{
    'env_name': 'BipedalWalker-v3',
    'max_step': 1600,
    'state_dim': 24,
    'action_dim': 4,
    'if_discrete': False,
    'target_return': 300
}
```

#### Training Workflow

For BipedalWalker-v3, ElegantRL provides multiple training modes to accommodate different computational resources:

```mermaid
flowchart TD
    config["Config Setup\nenv_name: BipedalWalker-v3\nstate_dim: 24\naction_dim: 4"]
    
    config --> singleProcess["Single Process\nargs.learner_gpus = 0\ntrain_and_evaluate()"]
    config --> multiProcess["Multi Process\nargs.learner_gpus = 0\ntrain_and_evaluate_mp()"]
    config --> multiGPU["Multi GPU\nargs.learner_gpus = [0,1,2,3]\ntrain_and_evaluate_mp()"]
    config --> tournament["Tournament-based\nargs.learner_gpus = [[0],[1],[2],[3]]\ntrain_and_evaluate_mp()"]
    
    singleProcess --> result["Trained Agent"]
    multiProcess --> result
    multiGPU --> result
    tournament --> result
```

#### Code Example

The training setup for BipedalWalker-v3 is available in [docs/source/tutorial/BipedalWalker-v3.rst:66-129]() and the Jupyter notebook [tutorial_BipedalWalker_v3.ipynb](). Key configuration includes:

```python
env_func = gym.make
env_args = {
    "env_num": 1,
    "env_name": "BipedalWalker-v3",
    "max_step": 1600,
    "state_dim": 24,
    "action_dim": 4,
    "if_discrete": False,
    "target_return": 300,
}
args = Arguments(AgentPPO, env_func=env_func, env_args=env_args)

# PPO-specific hyperparameters
args.target_step = args.max_step * 4
args.gamma = 0.98
args.eval_times = 2**4
```

You can then choose one of the training modes:

```python
# Single process training
args.learner_gpus = 0
train_and_evaluate(args)

# Or multi-process training
# args.learner_gpus = 0
# train_and_evaluate_mp(args)
```

Sources: [docs/source/tutorial/BipedalWalker-v3.rst:4-141](). [tutorial_BipedalWalker_v3.ipynb:1-313]().

### Additional OpenAI Gym Examples

ElegantRL also supports other OpenAI Gym environments like Hopper-v3. The setup follows a similar pattern to the previous examples, with environment-specific parameters:

```python
env_name = "Hopper-v3"
env_args = get_gym_env_args(gym.make(env_name), if_print=False)
args = Arguments(AgentPPO, env_func=gym.make, env_args=env_args)

# Hopper-specific hyperparameters
args.batch_size = 2**16
args.eval_times = 2**4
args.max_memo = 2**16
args.target_step = 2**16
```

Sources: [examples/tutorial_Hopper-v3.py:1-26]().

## Advanced Environment Examples

### NVIDIA Isaac Gym Environments

Isaac Gym provides GPU-accelerated physics simulation for reinforcement learning, enabling thousands of environments to run in parallel on a single workstation. ElegantRL supports Isaac Gym through specialized wrappers.

#### Environment Setup

The following diagram illustrates how ElegantRL interfaces with Isaac Gym environments:

```mermaid
flowchart TD
    IsaacGym["NVIDIA Isaac Gym"]
    IsaacWrapper["IsaacVecEnv/IsaacOneEnv\n(ElegantRL Wrappers)"]
    Agent["RL Agent\n(e.g., AgentPPO)"]
    Training["Training System\n(train_and_evaluate_mp)"]
    
    IsaacGym --> |"GPU-accelerated\nsimulation"| IsaacWrapper
    IsaacWrapper --> |"Batched\nstate/action\ninterfaces"| Agent
    IsaacWrapper --> |"Single environment\nfor evaluation"| Training
    Agent --> |"Batched actions"| IsaacWrapper
    Agent --> |"Training info"| Training
    
    subgraph "Environment Specifications"
        AntEnv["Ant\nstate_dim: 60\naction_dim: 8"]
        HumanoidEnv["Humanoid\nstate_dim: 108\naction_dim: 21"]
    end
    
    IsaacWrapper --> AntEnv
    IsaacWrapper --> HumanoidEnv
```

#### Code Example

To use Isaac Gym environments with ElegantRL, you need to configure your environment as follows:

```python
from elegantrl.envs.IsaacGym import IsaacVecEnv, IsaacOneEnv
import isaacgym
import torch  # import torch after importing IsaacGym modules

env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,  # Number of parallel environments
    'env_name': 'Ant',
    'max_step': 1000,
    'state_dim': 60,
    'action_dim': 8,
    'if_discrete': False,
    'target_return': 14000.0,
    'device_id': None,  # Set by worker
    'if_print': False,
}
```

After configuring the environment, you can initialize the agent and training process:

```python
from elegantrl.agents.AgentPPO import AgentPPO
from elegantrl.train.run import train_and_evaluate_mp

args = Arguments(agent=AgentPPO, env_func=env_func, env_args=env_args)

# Set up evaluation environment (single environment)
args.eval_env_func = IsaacOneEnv
args.eval_env_args = args.env_args.copy()
args.eval_env_args['env_num'] = 1

# Set hyperparameters
args.net_dim = 2**9
args.batch_size = args.net_dim * 4
args.target_step = args.max_step
args.repeat_times = 2**4

# Start training
args.worker_num = 1
args.learner_gpus = 0
train_and_evaluate_mp(args)
```

Sources: [docs/source/tutorial/isaacgym.rst:17-112](). [docs/source/tutorial/elegantrl-podracer.rst:72-119]().

### Custom Vectorized Environments

ElegantRL allows creating custom vectorized environments (VecEnv) for parallel simulation on GPUs, which can significantly speed up training.

#### Creating a Custom VecEnv

The following example shows the structure of a custom VecEnv for a chasing task:

```mermaid
classDiagram
    class ChasingVecEnv {
        +int dim
        +float init_distance
        +Tensor p0s
        +Tensor v0s
        +Tensor p1s
        +Tensor v1s
        +Tensor distances
        +Array current_steps
        +str env_name
        +int state_dim
        +int action_dim
        +int max_step
        +bool if_discrete
        +float target_return
        +int env_num
        +Device device
        +__init__(dim, env_num, device_id)
        +reset()
        +reset_env_i(env_i)
        +step(action1s)
        +get_state()
    }
```

The implementation typically includes:

1. An initialization function that sets up environment parameters
2. A reset function that initializes the state of all environments
3. A step function that processes actions and returns next states, rewards, and terminal flags

Key aspects for GPU acceleration:
- Use PyTorch tensors (`torch.Tensor`) for state/action data
- Perform batch operations on these tensors
- Process rewards and transitions in parallel
- Handle environment resets individually when termination conditions are met

Sources: [docs/source/tutorial/Creating_VecEnv.rst:1-116]().

## Training Approaches Comparison

ElegantRL provides multiple training approaches suitable for different environments and computational resources:

| Training Approach | Description | Suitable Environments | Resource Requirements |
|-------------------|-------------|------------------------|------------------------|
| Single Process | Basic training loop on a single CPU/GPU | Simple Gym environments | 1 CPU or GPU |
| Multi Process | Parallel training with worker processes | Standard environments | Multi-core CPU, 1+ GPU |
| Multi GPU | Distributed training across multiple GPUs | Complex environments | Multiple GPUs |
| Tournament-based | Ensemble training with evolutionary selection | Complex environments requiring exploration | Multiple GPUs, cloud resources |

The tournament-based ensemble training is particularly effective for complex environments, as it enables:
- Asynchronous training of multiple agents
- Automatic hyperparameter tuning through evolution
- Efficient use of cloud resources

Sources: [docs/source/tutorial/BipedalWalker-v3.rst:93-129](). [docs/source/tutorial/elegantrl-podracer.rst:10-69]().

## Performance Considerations

When selecting and configuring environments for ElegantRL, consider the following factors:

1. **Environment complexity**: More complex environments (higher state/action dimensions) require more training steps and computational resources.

2. **Training approach matching**: Match the training approach to the environment's complexity and your available resources.

3. **GPU acceleration**: For environments with large state/action spaces or requiring many parallel instances, use GPU-accelerated options like Isaac Gym.

4. **Hyperparameter tuning**: Key parameters affecting training performance include:
   - `target_step`: The number of steps to collect before an update
   - `gamma`: The discount factor for future rewards
   - `batch_size`: The batch size for network updates
   - `repeat_times`: The number of times to repeat updates with the same data

Different environments benefit from different hyperparameter settings, as shown in the examples above.

Sources: [docs/source/tutorial/LunarLanderContinuous-v2.rst:83-93](). [docs/source/tutorial/BipedalWalker-v3.rst:83-91](). [docs/source/tutorial/isaacgym.rst:94-107]().

---

# Page: Algorithm Examples

# Algorithm Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/plan_BipedalWalker-v3.py](examples/plan_BipedalWalker-v3.py)
- [examples/plan_DDPG_H.py](examples/plan_DDPG_H.py)
- [examples/plan_Hopper-v2_H.py](examples/plan_Hopper-v2_H.py)
- [examples/plan_Isaac_Gym.py](examples/plan_Isaac_Gym.py)
- [examples/plan_PPO_H.py](examples/plan_PPO_H.py)
- [requirements.txt](requirements.txt)
- [tutorial_Pendulum_v1.ipynb](tutorial_Pendulum_v1.ipynb)

</details>



This page provides concrete examples of how to use the various reinforcement learning algorithms implemented in ElegantRL. We cover basic examples with standard algorithms, advanced examples with H-term stability enhancements, and special environment implementations. For information about the theoretical foundations of these algorithms, see [Single-Agent Algorithms](#3.1) and [Multi-Agent Algorithms](#3.2). For examples focused on specific environments rather than algorithms, see [Environment Examples](#7.2).

## Algorithm Example Structure

In ElegantRL, algorithm examples typically follow a consistent pattern:
1. Import necessary modules
2. Define environment parameters 
3. Configure algorithm hyperparameters
4. Initialize the agent and training process
5. Execute training and evaluation

```mermaid
flowchart TD
    subgraph "Algorithm Example Structure"
        ImportModules["Import Modules"]
        EnvConfig["Environment Configuration"]
        AlgoConfig["Algorithm Hyperparameters"]
        AgentInit["Agent Initialization"]
        Train["Training Execution"]
        
        ImportModules --> EnvConfig
        EnvConfig --> AlgoConfig
        AlgoConfig --> AgentInit
        AgentInit --> Train
    end
```

Sources: [tutorial_Pendulum_v1.ipynb:102-117](), [examples/plan_BipedalWalker-v3.py:1-26]()

## Basic Algorithm Examples

### SAC Example with Pendulum

The Soft Actor-Critic (SAC) algorithm applied to the Pendulum environment demonstrates the core workflow for using ElegantRL:

```mermaid
flowchart TD
    subgraph "SAC for Pendulum Example"
        Config["Config/Arguments"]
        Agent["AgentSAC"]
        Env["Pendulum-v1"]
        
        Config --> |"configures"| Agent
        Config --> |"configures"| Env
        Agent --> |"interacts with"| Env
        Env --> |"provides states/rewards"| Agent
    end
    
    Config --> |"sets hyperparameters"| Hyperparams["Key Hyperparameters:
    - max_step = 1000
    - reward_scale = 0.5
    - gamma = 0.97
    - eval_times = 8"]
```

Key components:
- Environment setup with state dimension 3, action dimension 1
- Configuration of SAC agent parameters including learning rate and discount factor
- Proper reward scaling (2^-1) for the environment

Sources: [tutorial_Pendulum_v1.ipynb:119-161]()

### PPO Example with BipedalWalker

The Proximal Policy Optimization (PPO) algorithm applied to the BipedalWalker-v3 environment:

```mermaid
flowchart TD
    subgraph "PPO for BipedalWalker Example"
        Args["Arguments"]
        AgentPPO["AgentPPO"]
        BipedalWalker["BipedalWalker-v3"]
        TrainEval["train_and_evaluate"]
        
        Args --> |"initializes"| AgentPPO
        Args --> |"configures"| BipedalWalker
        AgentPPO --> |"trains on"| BipedalWalker
        Args --> TrainEval
        AgentPPO --> TrainEval
        BipedalWalker --> TrainEval
    end
```

Key components:
- Environment with state dimension 24, action dimension 4
- Target return set to 300
- PPO-specific parameters: gamma = 0.98, target_step = 4x max_step
- Training modes: single process, multi-process, multi-GPU, or tournament-based

Sources: [examples/plan_BipedalWalker-v3.py:1-46]()

## Algorithm Configuration Table

Common hyperparameters across different algorithms:

| Parameter | Description | Typical Values | Impact |
|-----------|-------------|----------------|--------|
| `net_dim` | Network width | 2^7 to 2^9 | Larger networks can learn more complex policies but require more computation |
| `batch_size` | Sample batch size | `net_dim` to `net_dim * 2` | Affects learning stability and speed |
| `learning_rate` | Optimizer learning rate | 2^-15 to 2^-14 | Controls update step size |
| `gamma` | Discount factor | 0.95 to 0.99 | Higher values prioritize long-term rewards |
| `target_step` | Steps before updating | `max_step` to `max_step * 4` | Determines experience collection before learning |
| `reward_scale` | Reward normalization | 2^-5 to 2^-1 | Helps stabilize learning across different reward scales |
| `worker_num` | Parallel workers | 2 to 8 | Increases experience collection speed |

Sources: [examples/plan_BipedalWalker-v3.py:21-25](), [tutorial_Pendulum_v1.ipynb:154-161]()

## Advanced Algorithm Examples with H-term

H-term is ElegantRL's stability enhancement that adds Hamiltonian-inspired regularization to policy optimization. These examples show how to configure algorithms with H-term for improved stability.

### DDPG with H-term

```mermaid
flowchart TD
    subgraph "DDPG-H Configuration Flow"
        ENV["Environment Selection"]
        AGENT["AgentDDPG / AgentDDPGHterm"]
        ARGS["Arguments Configuration"]
        HPARAMS["H-term Parameters"]
        TRAIN["Training Execution"]
        
        ENV --> ARGS
        AGENT --> ARGS
        ARGS --> HPARAMS
        HPARAMS --> TRAIN
        
        HPARAMS --- HParams["Key H-term params:
        - h_term_lambda
        - h_term_drop_rate
        - h_term_k_step
        - h_term_update_gap"]
    end
```

Key H-term parameters include:
- `h_term_lambda`: Regularization strength (typically 2^-3 to 2^-16)
- `h_term_drop_rate`: Rate for dropping regularization samples (typically 2^-2 to 2^-4)
- `h_term_k_step`: Number of steps for H-term calculation (typically 4 to 16)
- `h_term_update_gap`: Update frequency for H-term (typically 1 to 2)

Example environments include:
- Hopper-v2/v3
- Swimmer-v3
- Ant-v3
- HalfCheetah-v3
- Walker2d-v3
- Humanoid-v3

Sources: [examples/plan_DDPG_H.py:8-282]()

### PPO with H-term

PPO with H-term follows a similar pattern to DDPG-H but with PPO-specific parameters:

```mermaid
flowchart TD
    subgraph "PPO-H Agent Configuration"
        PPO["AgentPPO / AgentPPOHterm"]
        ENV["Environment"]
        ARGS["Arguments Object"]
        PPO_PARAMS["PPO Parameters"]
        H_PARAMS["H-term Parameters"]
        
        ENV --> ARGS
        PPO --> ARGS
        ARGS --> PPO_PARAMS
        ARGS --> H_PARAMS
        
        PPO_PARAMS --- PPOConfig["- lambda_gae_adv
        - lambda_entropy
        - if_use_gae
        - ratio_clip"]
        
        H_PARAMS --- HConfig["- h_term_drop_rate
        - h_term_lambda
        - h_term_k_step"]
    end
```

PPO-specific parameters:
- `lambda_gae_adv`: GAE parameter (typically 0.94-0.95)
- `lambda_entropy`: Entropy regularization (typically 0.02-0.05)
- `if_use_gae`: Whether to use Generalized Advantage Estimation
- `ratio_clip`: PPO clipping parameter (typically 0.2-0.4)

Sources: [examples/plan_PPO_H.py:11-298](), [examples/plan_Hopper-v2_H.py:6-60]()

## Special Environment Examples: Isaac Gym

Isaac Gym provides GPU-accelerated physics simulation that enables training on thousands of parallel environments. The example demonstrates how to configure PPO for Isaac Gym environments:

```mermaid
flowchart LR
    subgraph "Isaac Gym Integration"
        CONFIG["Environment Config"]
        ENV["IsaacVecEnv"]
        ARGS["Arguments"]
        AGENT["AgentPPO"]
        TRAIN["train_and_evaluate"]
        
        CONFIG --> |"creates"| ENV
        ENV --> |"configures"| ARGS
        ARGS --> |"initializes"| AGENT
        ARGS --> TRAIN
        AGENT --> TRAIN
        
        CONFIG --- EnvParams["- num_envs: 2048-16384
        - env_name: Ant/Humanoid/ShadowHand
        - sim_device_id: GPU ID
        - rl_device_id: GPU ID"]
    end
```

Key Isaac Gym parameters:
- `num_envs`: Number of parallel environments (typically 2048-16384)
- `sim_device_id`: GPU for physics simulation
- `rl_device_id`: GPU for RL algorithm
- `horizon_len`: Horizon length for PPO (typically 8-32 for Isaac Gym)
- Special environments: Ant, Humanoid, ShadowHand, Anymal, Ingenuity

Isaac Gym enables massive parallelization that dramatically speeds up training of RL agents compared to traditional environments.

Sources: [examples/plan_Isaac_Gym.py:1-117]()

## Common Training Modes

ElegantRL examples demonstrate several training modes:

```mermaid
flowchart TD
    subgraph "Training Execution Modes"
        FLAG["Execution Flag"]
        
        FLAG --> SINGLE["SingleProcess"]
        FLAG --> MULTI["MultiProcess"]
        FLAG --> MULTIGPU["MultiGPU"]
        FLAG --> TOURNAMENT["Tournament-based"]
        
        SINGLE --- S1["train_and_evaluate()
        Single GPU or CPU"]
        
        MULTI --- M1["train_and_evaluate_mp()
        Multiple processes
        Single GPU"]
        
        MULTIGPU --- MG1["train_and_evaluate_mp()
        Multiple processes
        Multiple GPUs"]
        
        TOURNAMENT --- T1["train_and_evaluate_mp()
        Tournament selection
        Multiple GPUs"]
    end
```

Training modes:
- `SingleProcess`: Basic training on a single GPU or CPU
- `MultiProcess`: Training with multiple processes on a single GPU
- `MultiGPU`: Training with multiple processes across multiple GPUs
- `Tournament-based`: Competitive training with tournament selection across multiple GPUs

Sources: [examples/plan_BipedalWalker-v3.py:28-46](), [examples/plan_DDPG_H.py:269-273](), [examples/plan_PPO_H.py:286-290]()

## Algorithm Selection Guide

A guide for selecting the appropriate algorithm based on environment characteristics:

| Environment Type | Continuous Action | Discrete Action | Sample Efficiency | Stability |
|------------------|-------------------|-----------------|-------------------|-----------|
| Simple tasks | DDPG, SAC | DQN, DoubleDQN | SAC (high) | PPO (high) |
| Complex locomotion | PPO, TD3 | - | TD3 (medium) | PPO-H (very high) |
| High-dimensional | PPO, SAC | PPO | SAC (high) | PPO-H (very high) |
| Exploration-heavy | SAC | - | SAC (high) | - |
| Physics simulation | PPO with Isaac Gym | - | - | PPO-H (very high) |

Sources: [examples/plan_DDPG_H.py:8-282](), [examples/plan_PPO_H.py:11-298](), [examples/plan_Isaac_Gym.py:1-117]()

## Algorithm Examples Workflow

This diagram illustrates the complete workflow from algorithm selection to results visualization:

```mermaid
flowchart TD
    subgraph "Algorithm Example Workflow"
        SELECT["Algorithm Selection"]
        CONFIG["Environment Configuration"]
        HYPER["Hyperparameter Tuning"]
        TRAIN["Training Execution"]
        EVAL["Evaluation"]
        VISUAL["Results Visualization"]
        
        SELECT --> CONFIG
        CONFIG --> HYPER
        HYPER --> TRAIN
        TRAIN --> EVAL
        EVAL --> VISUAL
        EVAL --> |"feedback"| HYPER
        
        SELECT --- Algo["- Value-based (DQN)
        - Policy Gradient (PPO)
        - Actor-Critic (SAC, DDPG)
        - With/without H-term"]
        
        CONFIG --- EnvConfig["- state_dim, action_dim
        - max_step
        - if_discrete
        - target_return"]
        
        HYPER --- HyperParams["- net_dim, batch_size
        - learning_rate, gamma
        - algorithm-specific params
        - H-term params (if used)"]
        
        TRAIN --- TrainModes["- Single/Multi Process
        - Single/Multi GPU
        - Tournament-based"]
        
        EVAL --- EvalMetrics["- MaxR: maximum reward
        - avgR: average reward
        - stdR: standard deviation
        - objA: actor objective
        - objC: critic objective"]
    end
```

Sources: [tutorial_Pendulum_v1.ipynb:208-216](), [examples/plan_BipedalWalker-v3.py:28-46]()

## Best Practices for Algorithm Examples

When using the algorithm examples, consider the following best practices:

1. **Start simple**: Begin with basic environments like Pendulum-v1 or CartPole-v1 before tackling complex environments
2. **Proper scaling**: Use appropriate `reward_scale` values for your environment
3. **Parameter tuning**: Focus on key parameters like `learning_rate`, `gamma`, and algorithm-specific parameters
4. **H-term for stability**: Use H-term variants for environments with challenging dynamics
5. **Resource allocation**: Match `worker_num` and GPU allocation to your hardware capabilities
6. **Monitoring progress**: Use the evaluator metrics to track learning progress
7. **Ensemble approaches**: For complex tasks, consider tournament-based training to find the best policy

Sources: [examples/plan_DDPG_H.py:8-282](), [examples/plan_PPO_H.py:11-298](), [tutorial_Pendulum_v1.ipynb:208-216]()