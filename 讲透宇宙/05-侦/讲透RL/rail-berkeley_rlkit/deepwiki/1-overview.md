<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlkit/launchers/skewfit_experiments.py](rlkit/launchers/skewfit_experiments.py)

</details>



RLkit is a PyTorch-based reinforcement learning framework designed to provide modular implementations of state-of-the-art reinforcement learning algorithms. This document provides a high-level overview of the framework's architecture, components, and key concepts. For detailed information about specific components, please refer to their respective wiki pages.

## Purpose and Scope

RLkit serves as a unified framework for implementing and experimenting with reinforcement learning algorithms. It is designed with a focus on modularity, allowing researchers and practitioners to:

- Implement and test new reinforcement learning algorithms
- Reuse common components across different algorithms
- Seamlessly work with both online and offline reinforcement learning
- Support goal-conditioned RL and meta-learning approaches
- Integrate with environments that use both state and image observations

Sources: [README.md:1-46]()

## High-Level Architecture

RLkit follows a modular architecture organized around several key components:

```mermaid
graph TD
    subgraph "Core Framework"
        BaseAlgo["BaseRLAlgorithm"]
        OnlineAlgo["OnlineRLAlgorithm"]
        BatchAlgo["BatchRLAlgorithm"]
        Logger["Logger"]
    end
    
    subgraph "Algorithm Implementations"
        SAC["Soft Actor-Critic"]
        TD3["Twin Delayed DDPG"]
        DQN["Deep Q-Network"]
        HER["Hindsight Experience Replay"]
        AWAC["Advantage Weighted Actor Critic"]
        IQL["Implicit Q-Learning"]
        SkewFit["Skew-Fit"]
    end
    
    subgraph "Data Management"
        ReplayBuffer["Replay Buffers"]
        DataCollector["Data Collectors"]
        PathBuilder["Path Builders"]
    end
    
    subgraph "Training & Evaluation"
        Trainer["Trainers"]
        ExpStrat["Exploration Strategies"]
        Rollout["Rollout Functions"]
    end
    
    subgraph "Environment Interfaces"
        EnvWrappers["Environment Wrappers"]
        VAEEnv["VAE-Wrapped Environments"]
        GoalEnv["Goal-Conditioned Environments"]
    end
    
    BaseAlgo --> OnlineAlgo
    BaseAlgo --> BatchAlgo
    OnlineAlgo --> SAC
    OnlineAlgo --> TD3
    OnlineAlgo --> DQN
    BatchAlgo --> IQL
    BatchAlgo --> AWAC
    
    SAC --> Trainer
    TD3 --> Trainer
    DQN --> Trainer
    
    DataCollector --> Rollout
    ExpStrat --> DataCollector
    
    HER --> ReplayBuffer
    SkewFit --> VAEEnv
```

Sources: [README.md:4-44]()

## Core Components

### Base Algorithm Frameworks

The core of RLkit is built around a hierarchical algorithm framework:

```mermaid
classDiagram
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector
        +evaluation_data_collector
        +replay_buffer
        +train()
        +_train()*
    }
    
    class OnlineRLAlgorithm {
        +_train()
        +collect_new_data()
    }
    
    class BatchRLAlgorithm {
        +offline_rl
        +_train()
        +load_dataset()
    }
    
    class TorchTrainer {
        <<interface>>
        +train_from_torch()
        +networks
    }
    
    TorchTrainer <|-- SACTrainer
    TorchTrainer <|-- TD3Trainer
    TorchTrainer <|-- DQNTrainer
    TorchTrainer <|-- IQLTrainer
    
    class DataCollector {
        <<interface>>
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    BaseRLAlgorithm -- TorchTrainer: uses
    BaseRLAlgorithm -- DataCollector: uses
```

- **BaseRLAlgorithm**: Abstract base class for all RL algorithms, defining the common training loop structure
- **OnlineRLAlgorithm**: Extends the base algorithm for online learning with environment interaction
- **BatchRLAlgorithm**: Specializes for learning from static datasets (offline RL) or mixed online-offline training

For more details, see [Base RL Algorithm](#2.1), [Online RL Algorithms](#2.2), and [Batch RL Algorithms](#2.3).

Sources: [README.md:64-76]()

### Algorithm Implementations

RLkit implements several state-of-the-art reinforcement learning algorithms:

| Algorithm | Type | Key Features | Documentation |
|-----------|------|--------------|---------------|
| Soft Actor-Critic (SAC) | Online | Entropy maximization, off-policy | [SAC](#3.1) |
| Twin Delayed DDPG (TD3) | Online | Twin Q-networks, target policy smoothing | [TD3](#3.2) |
| Deep Q-Network (DQN) | Online | Value-based, discrete actions | [DQN](#3.3) |
| Hindsight Experience Replay (HER) | Goal-conditioned | Goal relabeling, sparse rewards | [HER](#3.4) |
| Implicit Q-Learning (IQL) | Offline | Conservative Q-learning | [IQL](#3.5) |
| Skew-Fit | Exploration | State-covering goal-directed exploration | [Skew-Fit](#3.6) |
| PEARL | Meta-RL | Context-conditioned policies | [PEARL](#3.7) |

Sources: [README.md:4-44](), [rlkit/launchers/skewfit_experiments.py:20-566]()

### Data Management

RLkit provides several components for collecting and managing data:

```mermaid
classDiagram
    class ReplayBuffer {
        <<interface>>
        +add_sample()
        +random_batch()
    }
    
    ReplayBuffer <|-- SimpleReplayBuffer
    ReplayBuffer <|-- ObsDictReplayBuffer
    ObsDictReplayBuffer <|-- ObsDictRelabelingBuffer
    ObsDictRelabelingBuffer <|-- OnlineVaeRelabelingBuffer
    
    class DataCollector {
        <<interface>>
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
    PathCollector <|-- GoalConditionedPathCollector
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
    
    class PathBuilder {
        +add_sample()
        +get_all_stacked()
    }
    
    PathCollector -- PathBuilder: uses
```

- **Replay Buffers**: Store and sample transitions for off-policy learning
- **Data Collectors**: Gather experience by interacting with environments
- **Path Builders**: Construct trajectory data structures

For more details, see [Data Collection and Management](#4).

Sources: [rlkit/launchers/skewfit_experiments.py:500-509](), [rlkit/launchers/skewfit_experiments.py:529-544]()

### Training & Evaluation

The training and evaluation components handle the actual learning process:

```mermaid
flowchart TD
    subgraph "Training Loop"
        START["Start Training"] --> INIT["Initialize Networks, Env, Buffer"]
        INIT --> EXPLORE{"Online or Offline?"}
        EXPLORE -- "Online" --> COLLECT["Collect Initial Exploration Data"]
        COLLECT --> TRAIN_LOOP
        EXPLORE -- "Offline" --> LOAD["Load Offline Dataset"]
        LOAD --> TRAIN_LOOP
        
        subgraph TRAIN_LOOP["Training Loop"]
            EVAL["Collect Evaluation Data"]
            EXP["Collect Exploration Data"]
            SAMPLE["Sample Batch from Replay Buffer"]
            UPDATE["Update Networks via Trainer"]
            
            EVAL --> EXP
            EXP --> SAMPLE
            SAMPLE --> UPDATE
            UPDATE --> EXP
        end
        
        TRAIN_LOOP --> LOG["Log Statistics"]
        LOG --> END["End Training"]
    end
```

- **Trainers**: Implement algorithm-specific training logic
- **Exploration Strategies**: Define how to explore during data collection
- **Rollout Functions**: Execute policies in environments to collect trajectories
- **Logging and Evaluation**: Track experiment progress and evaluate policies

For more details, see [Logging and Evaluation](#2.4).

Sources: [README.md:149-186](), [rlkit/launchers/skewfit_experiments.py:519-528]()

### Environment Interfaces

RLkit provides various environment wrappers to support different types of observations and tasks:

```mermaid
classDiagram
    class Environment {
        <<interface>>
        +reset()
        +step()
        +render()
    }
    
    Environment <|-- ImageEnv
    Environment <|-- GoalConditionedEnv
    
    ImageEnv <|-- VAEWrappedEnv
    
    class ImageEnv {
        +observation_space
        +imsize
        +get_image()
    }
    
    class VAEWrappedEnv {
        +vae
        +get_latent_observation()
    }
    
    class GoalConditionedEnv {
        +goal_space
        +sample_goal()
        +compute_reward()
    }
```

- **Environment Wrappers**: Modify environment behavior or observations
- **Goal-Conditioned Environments**: Support learning with goal-conditioned rewards
- **VAE-Wrapped Environments**: Use latent representations for observations and goals

For more details, see [Environment Interfaces](#5).

Sources: [rlkit/launchers/skewfit_experiments.py:300-407]()

## Data Flow in Training

The following diagram illustrates how data flows between components during training:

```mermaid
flowchart LR
    subgraph "Core Components"
        ENV["Environment"]
        POLICY["Policy"]
        COLLECTOR["Data Collector"]
        BUFFER["Replay Buffer"]
        TRAINER["Trainer"]
        NETWORKS["Networks (Q-functions, etc.)"]
    end
    
    ENV -- "observations, rewards" --> COLLECTOR
    POLICY -- "actions" --> COLLECTOR
    COLLECTOR -- "trajectories" --> BUFFER
    BUFFER -- "batches" --> TRAINER
    TRAINER -- "updates" --> NETWORKS
    NETWORKS -- "weights" --> POLICY
    
    subgraph "Control Flow"
        ALGORITHM["RL Algorithm"]
    end
    
    ALGORITHM -- "orchestrates" --> COLLECTOR
    ALGORITHM -- "calls" --> TRAINER
    ALGORITHM -- "manages" --> BUFFER
```

The typical workflow in RLkit:

1. The RL algorithm initializes the environment, policy, and data structures
2. For online algorithms:
   - The data collector uses the policy to interact with the environment
   - Collected trajectories are stored in the replay buffer
3. The trainer samples data from the buffer and updates the policy/value networks
4. The updated policy is evaluated periodically
5. The cycle repeats until convergence or a maximum number of iterations

This modular design allows researchers to swap out components (e.g., different replay buffers, policies, or exploration strategies) while keeping the overall workflow intact.

Sources: [README.md:64-76](), [rlkit/launchers/skewfit_experiments.py:546-565]()

## Installation and Usage

RLkit can be installed using conda environments provided in the repository or via pip:

```
pip install -e .
```

To use a GPU, call the `set_gpu_mode` function before launching your scripts:

```python
import rlkit.torch.pytorch_util as ptu
ptu.set_gpu_mode(True)
```

For examples of how to use each algorithm, refer to the example scripts in the repository.

Sources: [README.md:102-142]()

---

