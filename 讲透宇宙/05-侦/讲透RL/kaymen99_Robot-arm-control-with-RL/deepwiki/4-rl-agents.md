<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 4 RL Agents · fetched 2026-12-07 -->

# RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/ddpg.py](agents/ddpg.py)
- [agents/td3.py](agents/td3.py)

</details>



## Purpose and Scope

This document provides an overview of the reinforcement learning agents implemented in the robot arm control system. The system includes two actor-critic algorithms: DDPG (Deep Deterministic Policy Gradient) and TD3 (Twin Delayed Deep Deterministic Policy Gradient). Both agents are designed for continuous control tasks in the PandaReach-v3 environment.

For detailed implementation specifics of each agent, see [TD3 Agent](#4.1) and [DDPG Agent](#4.2). For information about the neural network architectures used by these agents, see [Neural Networks](#3). For supporting components like memory management and experience replay, see [Supporting Components](#5).

## Agent Architecture Overview

The system implements two distinct agent architectures that share common foundations but differ in their approach to value estimation and policy updates.

```mermaid
graph TB
    subgraph "Common Components"
        ActorNetwork["ActorNetwork"]
        CriticNetwork["CriticNetwork"]
        ReplayBuffer["ReplayBuffer"]
        Environment["PandaReach-v3 Environment"]
    end

    subgraph "DDPGAgent Architecture"
        DDPGAgent["DDPGAgent"]
        DDPG_Actor["actor: ActorNetwork"]
        DDPG_Critic["critic: CriticNetwork"]
        DDPG_TargetActor["target_actor: ActorNetwork"]
        DDPG_TargetCritic["target_critic: CriticNetwork"]
        DDPG_Memory["memory: ReplayBuffer"]
        
        DDPGAgent --> DDPG_Actor
        DDPGAgent --> DDPG_Critic
        DDPGAgent --> DDPG_TargetActor
        DDPGAgent --> DDPG_TargetCritic
        DDPGAgent --> DDPG_Memory
    end

    subgraph "TD3Agent Architecture"
        TD3Agent["TD3Agent"]
        TD3_Actor["actor: ActorNetwork"]
        TD3_Critic1["critic_1: CriticNetwork"]
        TD3_Critic2["critic_2: CriticNetwork"]
        TD3_TargetActor["target_actor: ActorNetwork"]
        TD3_TargetCritic1["target_critic_1: CriticNetwork"]
        TD3_TargetCritic2["target_critic_2: CriticNetwork"]
        TD3_Memory["memory: ReplayBuffer"]
        
        TD3Agent --> TD3_Actor
        TD3Agent --> TD3_Critic1
        TD3Agent --> TD3_Critic2
        TD3Agent --> TD3_TargetActor
        TD3Agent --> TD3_TargetCritic1
        TD3Agent --> TD3_TargetCritic2
        TD3Agent --> TD3_Memory
    end

    ActorNetwork -.-> DDPG_Actor
    ActorNetwork -.-> TD3_Actor
    CriticNetwork -.-> DDPG_Critic
    CriticNetwork -.-> TD3_Critic1
    CriticNetwork -.-> TD3_Critic2
    ReplayBuffer -.-> DDPG_Memory
    ReplayBuffer -.-> TD3_Memory
```

**Sources:** [agents/ddpg.py:32-144](), [agents/td3.py:30-236]()

## Comparative Analysis

The two agents implement different approaches to address the challenges of continuous control in reinforcement learning:

| Feature | DDPGAgent | TD3Agent |
|---------|-----------|----------|
| **Critic Networks** | Single critic | Twin critics (`critic_1`, `critic_2`) |
| **Actor Updates** | Every learning step | Delayed updates (`update_actor_interval=2`) |
| **Target Policy** | Standard target actions | Target policy smoothing with noise |
| **Q-value Estimation** | Single Q-value | Minimum of twin Q-values |
| **Warmup Period** | Not implemented | Configurable warmup period |
| **Batch Size** | 64 | 256 |
| **Tau (Soft Update)** | 0.005 | 0.05 |

**Sources:** [agents/ddpg.py:14-29](), [agents/td3.py:8-28]()

## Key Implementation Differences

### TD3 Enhancements

TD3 implements several key improvements over DDPG to address overestimation bias and improve training stability:

```mermaid
graph TB
    subgraph "TD3 Learning Process"
        SampleBatch["Sample batch from memory"]
        TargetActions["Calculate target actions with noise"]
        TwinCritics["Compute Q-values from both critics"]
        MinimumQ["Take minimum Q-value"]
        CriticUpdate["Update both critic networks"]
        DelayedActor["Delayed actor update<br/>(every 2 critic updates)"]
        TargetUpdate["Soft update target networks"]
        
        SampleBatch --> TargetActions
        TargetActions --> TwinCritics
        TwinCritics --> MinimumQ
        MinimumQ --> CriticUpdate
        CriticUpdate --> DelayedActor
        DelayedActor --> TargetUpdate
    end

    subgraph "DDPG Learning Process"
        DDPGSample["Sample batch from memory"]
        DDPGCritic["Update single critic network"]
        DDPGActor["Update actor network"]
        DDPGTarget["Soft update target networks"]
        
        DDPGSample --> DDPGCritic
        DDPGCritic --> DDPGActor
        DDPGActor --> DDPGTarget
    end
```

**Sources:** [agents/td3.py:90-156](), [agents/ddpg.py:63-101]()

### Action Selection Mechanisms

Both agents implement different strategies for action selection during training:

```mermaid
graph TB
    subgraph "DDPGAgent.choose_action"
        DDPGState["Convert state to tensor"]
        DDPGActor["Get action from actor network"]
        DDPGNoise["Add Gaussian noise if not evaluating"]
        DDPGClip["Clip action to valid range"]
        
        DDPGState --> DDPGActor
        DDPGActor --> DDPGNoise
        DDPGNoise --> DDPGClip
    end

    subgraph "TD3Agent.choose_action"
        TD3Warmup{"time_step < warmup?"}
        TD3Random["Generate random action"]
        TD3State["Convert state to tensor"]
        TD3Actor["Get action from actor network"]
        TD3Noise["Add exploration noise"]
        TD3Clip["Clip action to valid range"]
        
        TD3Warmup -->|Yes| TD3Random
        TD3Warmup -->|No| TD3State
        TD3State --> TD3Actor
        TD3Actor --> TD3Noise
        TD3Random --> TD3Noise
        TD3Noise --> TD3Clip
    end
```

**Sources:** [agents/ddpg.py:51-57](), [agents/td3.py:55-82]()

## Common Agent Interface

Both agents implement a consistent interface for integration with the training pipeline:

### Core Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize agent with environment | `env`, `input_dims` |
| `choose_action` | Select action for given state | `observation`, `evaluate=False` |
| `remember` | Store experience in replay buffer | `state`, `action`, `reward`, `new_state`, `done` |
| `learn` | Execute learning algorithm | None |
| `save_models` | Save network weights | None |
| `load_models` | Load network weights | None |

### Shared Hyperparameters

Both agents share several common hyperparameters defined at the module level:

```python
# Learning rates
alpha = 0.001  # Actor network learning rate
beta = 0.002   # Critic network learning rate

# Algorithm parameters
gamma = 0.99   # Discount factor
max_size = 10**6  # Replay buffer size
noise_factor = 0.1  # Exploration noise
```

**Sources:** [agents/ddpg.py:6-29](), [agents/td3.py:7-28]()

## Network Integration

Both agents utilize the same neural network architectures but instantiate them differently:

```mermaid
graph TB
    subgraph "Network Initialization"
        InitNetworks["_initialize_networks()"]
        
        subgraph "DDPG Networks"
            DDPGActorNet["ActorNetwork(name='actor', model='ddpg')"]
            DDPGCriticNet["CriticNetwork(name='critic', model='ddpg')"]
            DDPGTargetActorNet["ActorNetwork(name='target_actor', model='ddpg')"]
            DDPGTargetCriticNet["CriticNetwork(name='target_critic', model='ddpg')"]
        end
        
        subgraph "TD3 Networks"
            TD3ActorNet["ActorNetwork(name='actor', model='TD3')"]
            TD3Critic1Net["CriticNetwork(name='critic_1', model='TD3')"]
            TD3Critic2Net["CriticNetwork(name='critic_2', model='TD3')"]
            TD3TargetActorNet["ActorNetwork(name='target_actor', model='TD3')"]
            TD3TargetCritic1Net["CriticNetwork(name='target_critic_1', model='TD3')"]
            TD3TargetCritic2Net["CriticNetwork(name='target_critic_2', model='TD3')"]
        end
    end
    
    InitNetworks --> DDPGActorNet
    InitNetworks --> TD3ActorNet
```

**Sources:** [agents/ddpg.py:134-144](), [agents/td3.py:201-218]()

## Memory Management

Both agents utilize the same `ReplayBuffer` implementation but with different batch sizes and sampling strategies. The memory interface is consistent across both implementations through the `remember` method, which serves as a wrapper for the buffer's `store_transition` method.

**Sources:** [agents/ddpg.py:44, 59-60](), [agents/td3.py:49, 84-88]()

---

