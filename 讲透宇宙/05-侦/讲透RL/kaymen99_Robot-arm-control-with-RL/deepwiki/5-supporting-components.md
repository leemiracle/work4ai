<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 5 Supporting Components · fetched 2026-12-07 -->

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)
- [utils/HER.py](utils/HER.py)

</details>



## Purpose and Scope

This document covers the key supporting components that enable the reinforcement learning system to function effectively. These components provide essential infrastructure for experience storage, replay, and augmentation that are utilized by both DDPG and TD3 agents during training.

The supporting components include the replay buffer for experience storage and the Hindsight Experience Replay (HER) system for experience augmentation. For detailed implementation information about specific components, see [Replay Buffer](#5.1) and [Hindsight Experience Replay](#5.2).

## System Architecture Overview

The supporting components form the backbone of the off-policy reinforcement learning system, enabling efficient experience storage and reuse:

```mermaid
graph TB
    subgraph "Training Scripts"
        DDPGTraining["training/ddpg_her.py"]
        TD3Training["training/td3_her_training.py"]
    end
    
    subgraph "RL Agents"
        DDPGAgent["agents/ddpg.py::DDPGAgent"]
        TD3Agent["agents/td3.py::TD3Agent"]
    end
    
    subgraph "Supporting Components"
        ReplayBuffer["replay_memory/ReplayBuffer.py::ReplayBuffer"]
        HERModule["utils/HER.py::her_augmentation"]
    end
    
    subgraph "Environment"
        PandaEnv["panda_gym::PandaReach-v3"]
    end
    
    DDPGTraining --> DDPGAgent
    TD3Training --> TD3Agent
    
    DDPGAgent --> ReplayBuffer
    TD3Agent --> ReplayBuffer
    
    DDPGTraining --> HERModule
    TD3Training --> HERModule
    
    HERModule --> ReplayBuffer
    
    DDPGAgent --> PandaEnv
    TD3Agent --> PandaEnv
    
    HERModule --> PandaEnv
```

**Sources:** [README.md:1-71](), [replay_memory/ReplayBuffer.py:1-34](), [utils/HER.py:1-25]()

## Component Interaction Flow

The supporting components work together to enhance the learning process through experience storage and augmentation:

```mermaid
sequenceDiagram
    participant Agent as "DDPGAgent/TD3Agent"
    participant Env as "PandaReach-v3"
    participant Buffer as "ReplayBuffer"
    participant HER as "her_augmentation"
    participant Training as "Training Script"
    
    Agent->>Env: "step(action)"
    Env-->>Agent: "obs, reward, done, info"
    Agent->>Buffer: "store_transition(state, action, reward, new_state, done)"
    
    Note over Training: "End of episode"
    Training->>HER: "her_augmentation(agent, obs_array, actions, new_obs_array)"
    
    loop "k=4 times per transition"
        HER->>Env: "compute_reward(future_achgoal, future_achgoal, 1.0)"
        Env-->>HER: "reward"
        HER->>Agent: "remember(state, action, reward, next_state, True)"
        Agent->>Buffer: "store_transition(...)"
    end
    
    Note over Agent: "Learning phase"
    Agent->>Buffer: "sample(batch_size)"
    Buffer-->>Agent: "states, actions, rewards, new_states, dones"
```

**Sources:** [replay_memory/ReplayBuffer.py:13-22](), [utils/HER.py:4-25]()

## Core Components

### ReplayBuffer Class

The `ReplayBuffer` class provides efficient storage and sampling of experiences for off-policy learning algorithms.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ReplayBuffer` | Experience storage and sampling | `store_transition()`, `sample()` |
| Memory Arrays | Efficient numpy-based storage | `states`, `actions`, `rewards`, `new_states`, `terminal_state` |
| Circular Buffer | Fixed-size memory with automatic overwriting | Managed by `counter` and `size` |

The buffer maintains a fixed-size memory that automatically overwrites old experiences when full, ensuring constant memory usage during training.

**Sources:** [replay_memory/ReplayBuffer.py:3-34]()

### HER Augmentation System

The HER system enhances learning in sparse reward environments by relabeling past experiences with different goals.

| Component | Purpose | Parameters |
|-----------|---------|------------|
| `her_augmentation()` | Experience relabeling and augmentation | `agent`, `obs_array`, `actions`, `new_obs_array` |
| Future Goal Sampling | Selects random future states as goals | `k=4` augmentations per transition |
| Reward Computation | Computes rewards for relabeled experiences | Uses `agent.env.compute_reward()` |

The system creates additional learning experiences by treating achieved states from the episode as desired goals, significantly improving sample efficiency in goal-conditioned environments.

**Sources:** [utils/HER.py:4-25]()

## Component Integration

The supporting components integrate seamlessly with the agent-environment interaction loop:

```mermaid
graph LR
    subgraph "Experience Collection"
        EnvStep["env.step()"]
        DirectStore["buffer.store_transition()"]
        TrajStore["Trajectory Arrays"]
    end
    
    subgraph "Experience Augmentation"
        HERFunc["her_augmentation()"]
        GoalRelabel["Goal Relabeling"]
        RewardComp["env.compute_reward()"]
        AugStore["agent.remember()"]
    end
    
    subgraph "Experience Sampling"
        BatchSample["buffer.sample()"]
        AgentLearn["agent.learn()"]
    end
    
    EnvStep --> DirectStore
    EnvStep --> TrajStore
    TrajStore --> HERFunc
    HERFunc --> GoalRelabel
    GoalRelabel --> RewardComp
    RewardComp --> AugStore
    AugStore --> DirectStore
    DirectStore --> BatchSample
    BatchSample --> AgentLearn
```

**Sources:** [replay_memory/ReplayBuffer.py:13-34](), [utils/HER.py:4-25]()

## Technical Specifications

### Memory Management

The replay buffer uses a circular buffer approach with the following characteristics:

- **Fixed Size**: Configurable maximum capacity prevents memory overflow
- **Circular Overwriting**: Old experiences are automatically replaced when capacity is reached
- **Efficient Sampling**: Random batch sampling without replacement for training
- **Numpy Arrays**: Optimized storage using contiguous memory arrays

### HER Parameters

The HER augmentation system uses specific hyperparameters:

- **k=4**: Number of future goals sampled per original transition
- **Future Strategy**: Random sampling from future timesteps in the same episode
- **Reward Computation**: Uses environment's native reward function for consistency
- **State Concatenation**: Combines observation, achieved goal, and desired goal

**Sources:** [replay_memory/ReplayBuffer.py:4-11](), [utils/HER.py:5-6]()

## Performance Considerations

The supporting components are designed for efficient operation during training:

- **Memory Efficiency**: Fixed-size arrays prevent memory growth during long training sessions
- **Sampling Speed**: Numpy-based operations ensure fast batch sampling
- **HER Overhead**: 4x experience augmentation provides significant learning benefits with manageable computational cost
- **Buffer Size**: Configurable to balance memory usage with experience diversity

These components enable stable, efficient training of both DDPG and TD3 agents in the goal-conditioned robotic manipulation environment.

**Sources:** [replay_memory/ReplayBuffer.py:24-34](), [utils/HER.py:9-25]()

---

