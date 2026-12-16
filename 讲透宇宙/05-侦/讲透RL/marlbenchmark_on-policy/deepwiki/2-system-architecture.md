<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/runner/separated/base_runner.py](onpolicy/runner/separated/base_runner.py)
- [onpolicy/runner/shared/base_runner.py](onpolicy/runner/shared/base_runner.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical overview of the on-policy Multi-Agent Reinforcement Learning (MARL) system architecture. It covers the core components and their relationships, focusing on how they interact to implement algorithms such as MAPPO (Multi-Agent Proximal Policy Optimization). For information about specific algorithms, see [Algorithms](#3), and for detailed training procedures, see [Training Pipeline](#2.1).

## Core Architecture Components

The codebase follows a modular design with four main component types:

1. **Runners:** Manage the training/evaluation process and orchestrate component interactions
2. **Algorithms:** Implement reinforcement learning algorithms (MAPPO, HAPPO, etc.)
3. **Environments:** Provide interfaces to various multi-agent environments
4. **Utilities:** Support functionality such as replay buffers and value normalization

```mermaid
graph TD
    subgraph "Component Hierarchy"
        Scripts["Training Scripts"]
        Runners["Runners"]
        Algorithms["Algorithms"]
        Environments["Environments"]
        Utilities["Utilities"]
        
        Scripts --> Runners
        Runners --> Algorithms
        Runners --> Environments
        Algorithms --> Utilities
    end

    subgraph "Code Structure"
        BaseRunner["base_runner.py"]
        RMAPPO["r_mappo.py"]
        RMAPPOPolicy["rMAPPOPolicy.py"]
        SharedBuffer["shared_buffer.py"]
        SeparatedBuffer["separated_buffer.py"]
        ValueNorm["valuenorm.py"]
        
        BaseRunner --> |"initializes"| RMAPPO
        RMAPPO --> |"trains"| RMAPPOPolicy
        BaseRunner --> |"uses"| SharedBuffer
        BaseRunner --> SeparatedBuffer
        RMAPPO --> |"uses"| ValueNorm
    end
```

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/algorithms/r_mappo/r_mappo.py](), [onpolicy/utils/valuenorm.py](), [README.md]()

## Runner System

The Runner component is the central orchestrator responsible for training and evaluation. There are two types of runners:

1. **SharedRunner:** Uses a single policy for all agents (centralized training)
2. **SeparatedRunner:** Uses separate policies for each agent (decentralized training)

```mermaid
graph TD
    subgraph "Runner Hierarchy"
        BaseRunner["Runner (Abstract Base)"]
        SharedRunner["SharedRunner"]
        SeparatedRunner["SeparatedRunner"]
        
        BaseRunner --> SharedRunner
        BaseRunner --> SeparatedRunner
    end

    subgraph "Runner API"
        run["run()"]
        warmup["warmup()"]
        collect["collect(step)"]
        insert["insert(data)"]
        compute["compute()"]
        train["train()"]
        save["save()"]
        
        BaseRunner --> run
        BaseRunner --> warmup
        BaseRunner --> collect
        BaseRunner --> insert
        BaseRunner --> compute
        BaseRunner --> train
        BaseRunner --> save
    end
```

Each Runner initializes several key components:
- Environment(s) for training and evaluation
- Policy network(s) based on selected algorithm
- Replay buffer for storing training data
- Trainer for policy updates

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/runner/separated/base_runner.py]()

## Algorithm System

The main algorithm is MAPPO (Multi-Agent PPO), implemented in the `R_MAPPO` class. The algorithm system handles policy training and updates.

```mermaid
graph TD
    subgraph "R_MAPPO Components"
        RMAPPO["R_MAPPO (Trainer)"]
        RMAPPOPolicy["R_MAPPOPolicy"]
        
        RMAPPO --> |"trains"| RMAPPOPolicy
        RMAPPOPolicy --> Actor["Actor Network"]
        RMAPPOPolicy --> Critic["Critic Network"]
    end

    subgraph "Training Methods"
        train["train(buffer)"]
        ppo_update["ppo_update(sample)"]
        cal_value_loss["cal_value_loss()"]
        
        train --> ppo_update
        ppo_update --> cal_value_loss
    end
```

The `R_MAPPO` class contains the following key methods:
- `train(buffer)`: Performs policy updates using data from the replay buffer
- `ppo_update(sample)`: Updates actor and critic networks using PPO algorithm
- `cal_value_loss()`: Calculates value function loss for critic updates

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:8-233]()

## Replay Buffer System

The replay buffer system stores and processes experiences for training. There are two types of buffers:

1. **SharedReplayBuffer:** Used with SharedRunner for centralized training
2. **SeparatedReplayBuffer:** Used with SeparatedRunner for decentralized training

```mermaid
graph TD
    subgraph "Buffer Components"
        Buffer["ReplayBuffer"]
        SharedBuffer["SharedReplayBuffer"]
        SeparatedBuffer["SeparatedReplayBuffer"]
        
        Buffer --> SharedBuffer
        Buffer --> SeparatedBuffer
    end

    subgraph "Buffer Storage"
        obs["observations"]
        share_obs["shared_observations"]
        rewards["rewards"]
        actions["actions"]
        masks["masks"]
        value_preds["value_predictions"]
        returns["returns"]
        
        Buffer --> obs
        Buffer --> share_obs
        Buffer --> rewards
        Buffer --> actions
        Buffer --> masks
        Buffer --> value_preds
        Buffer --> returns
    end

    subgraph "Buffer Methods"
        compute_returns["compute_returns()"]
        feed_forward_generator["feed_forward_generator()"]
        recurrent_generator["recurrent_generator()"]
        
        Buffer --> compute_returns
        Buffer --> feed_forward_generator
        Buffer --> recurrent_generator
    end
```

Key buffer functionalities:
- Store trajectory data (observations, actions, rewards, etc.)
- Compute returns and advantages for RL training
- Generate mini-batches for policy updates

Sources: [onpolicy/runner/shared/base_runner.py:95-99](), [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## Value Normalization

The `ValueNorm` class provides value function normalization to stabilize training:

```mermaid
graph TD
    subgraph "ValueNorm Class"
        ValueNorm["ValueNorm"]
        RunningStats["Running Statistics"]
        
        ValueNorm --> RunningStats
        RunningStats --> running_mean["running_mean"]
        RunningStats --> running_mean_sq["running_mean_sq"]
        RunningStats --> debiasing_term["debiasing_term"]
    end

    subgraph "ValueNorm Methods"
        update["update(input_vector)"]
        normalize["normalize(input_vector)"]
        denormalize["denormalize(input_vector)"]
        running_mean_var["running_mean_var()"]
        
        ValueNorm --> update
        ValueNorm --> normalize
        ValueNorm --> denormalize
        ValueNorm --> running_mean_var
    end
```

Key functions of ValueNorm:
- Track running statistics of value function outputs
- Normalize values to stabilize training
- Denormalize values for reward calculation

Sources: [onpolicy/utils/valuenorm.py:1-79](), [onpolicy/algorithms/r_mappo/r_mappo.py:47-50]()

## Training Data Flow

The following diagram illustrates how data flows through the system during training:

```mermaid
sequenceDiagram
    participant Runner as Runner
    participant Env as Environment
    participant Policy as Policy
    participant Buffer as ReplayBuffer
    participant Algorithm as R_MAPPO
    
    Runner->>Env: reset()
    loop Episode Steps
        Runner->>Policy: get_actions(obs)
        Policy-->>Runner: actions
        Runner->>Env: step(actions)
        Env-->>Runner: next_obs, rewards, dones
        Runner->>Buffer: insert(obs, actions, rewards, etc.)
    end
    Runner->>Buffer: compute_returns()
    Runner->>Algorithm: train(buffer)
    Algorithm->>Policy: update actor & critic
    Algorithm-->>Runner: training_info
```

Sources: [onpolicy/runner/shared/base_runner.py:101-141]()

## Runner Initialization and Algorithm Selection

The Runner is initialized with configuration parameters that determine which algorithm and environment to use:

```mermaid
graph TD
    subgraph "Runner Initialization"
        config["Configuration"]
        all_args["all_args"]
        
        config --> all_args
        all_args --> algorithm_name["algorithm_name"]
        all_args --> env_name["env_name"]
        all_args --> use_centralized_V["use_centralized_V"]
    end

    subgraph "Algorithm Selection"
        algorithm_name --> RMAPPO["R_MAPPO"]
        algorithm_name --> MAT["MAT"]
        algorithm_name --> HAPPO["HAPPO"]
        algorithm_name --> HATRPO["HATRPO"]
    end

    subgraph "Runner Type Selection"
        use_share_policy["share_policy"]
        
        use_share_policy --> |True| SharedRunner["SharedRunner"]
        use_share_policy --> |False| SeparatedRunner["SeparatedRunner"]
    end
```

Algorithm selection logic:
- For MAPPO/RMAPPO, the system initializes `R_MAPPO` from [onpolicy/algorithms/r_mappo/r_mappo.py]()
- For MAT, the system initializes `MATTrainer` from [onpolicy/algorithms/mat/mat_trainer.py]()
- For HAPPO/HATRPO, the system uses decentralized training with `SeparatedRunner`

Sources: [onpolicy/runner/shared/base_runner.py:66-72](), [onpolicy/runner/separated/base_runner.py:70-78]()

## Component Integration Table

The following table shows how the main components are integrated:

| Component              | Initialized By       | Interacts With                               | Purpose                                     |
|------------------------|----------------------|----------------------------------------------|---------------------------------------------|
| Runner                 | Training Script      | Environment, Algorithm, Buffer               | Orchestrate training process                |
| R_MAPPO                | Runner               | R_MAPPOPolicy, Buffer, ValueNorm             | Implement MAPPO algorithm                   |
| R_MAPPOPolicy          | Runner               | Actor Network, Critic Network                | Define policy networks                      |
| SharedReplayBuffer     | SharedRunner         | Environment data, R_MAPPO                    | Store and process experiences               |
| SeparatedReplayBuffer  | SeparatedRunner      | Environment data, R_MAPPO                    | Store agent-specific experiences            |
| ValueNorm              | R_MAPPO              | Value function outputs                       | Normalize value function                    |

Sources: [onpolicy/runner/shared/base_runner.py](), [onpolicy/algorithms/r_mappo/r_mappo.py]()

## System Extensibility

The system architecture is designed for extensibility:

1. **Algorithm Extensibility**: New algorithms can be added by:
   - Creating a new algorithm class in the algorithms folder
   - Adding algorithm selection logic in the Runner

2. **Environment Extensibility**: New environments can be added by:
   - Creating a new environment wrapper in the envs folder
   - Adding environment selection logic in the Runner

3. **Runner Extensibility**: Custom training loops can be implemented by:
   - Extending the base Runner class
   - Overriding methods like `run()`, `collect()`, etc.

Sources: [README.md:14-20](), [onpolicy/runner/shared/base_runner.py:66-72]()

---

