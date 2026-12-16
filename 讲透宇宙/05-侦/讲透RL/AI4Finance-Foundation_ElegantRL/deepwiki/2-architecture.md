<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 2 Architecture · fetched 2026-11-13 -->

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

