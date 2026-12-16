<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 4 Algorithms · fetched 2026-12-07 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/a2c_continuous.py](rl_games/algos_torch/a2c_continuous.py)
- [rl_games/algos_torch/a2c_discrete.py](rl_games/algos_torch/a2c_discrete.py)
- [rl_games/algos_torch/central_value.py](rl_games/algos_torch/central_value.py)
- [rl_games/algos_torch/network_builder.py](rl_games/algos_torch/network_builder.py)
- [rl_games/algos_torch/sac_agent.py](rl_games/algos_torch/sac_agent.py)
- [rl_games/algos_torch/sac_helper.py](rl_games/algos_torch/sac_helper.py)
- [rl_games/algos_torch/torch_ext.py](rl_games/algos_torch/torch_ext.py)
- [rl_games/common/a2c_common.py](rl_games/common/a2c_common.py)
- [rl_games/common/schedulers.py](rl_games/common/schedulers.py)
- [rl_games/configs/brax/sac_ant.yaml](rl_games/configs/brax/sac_ant.yaml)
- [rl_games/configs/brax/sac_humanoid.yaml](rl_games/configs/brax/sac_humanoid.yaml)
- [rl_games/configs/mujoco/sac_ant_envpool.yaml](rl_games/configs/mujoco/sac_ant_envpool.yaml)
- [rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml](rl_games/configs/mujoco/sac_halfcheetah_envpool.yaml)

</details>



This document covers the reinforcement learning algorithm implementations in RL Games. The framework supports multiple RL algorithms with both on-policy and off-policy training methods. For information about the neural network architectures used by these algorithms, see [Neural Networks and Models](#5). For details about environment integration patterns, see [Environments](#6).

## Supported Algorithms

RL Games implements several core reinforcement learning algorithms optimized for high-performance training:

### A2C (Advantage Actor-Critic)
The A2C implementation forms the foundation of the framework and supports multiple action space types. The base implementation uses PPO (Proximal Policy Optimization) modifications for stable training.

### SAC (Soft Actor-Critic) 
An off-policy algorithm for continuous control tasks that uses entropy regularization and replay buffers for sample-efficient learning.

### Self-Play Training
Specialized training setup for competitive multi-agent environments where agents learn by playing against themselves.

## Algorithm Class Hierarchy

```mermaid
graph TB
    subgraph "Base Interfaces"
        BaseAlgorithm["BaseAlgorithm<br/>interfaces/base_algorithm.py"]
    end
    
    subgraph "A2C Family"
        A2CBase["A2CBase<br/>common/a2c_common.py<br/>Base implementation"]
        ContinuousA2CBase["ContinuousA2CBase<br/>common/a2c_common.py"]
        DiscreteA2CBase["DiscreteA2CBase<br/>common/a2c_common.py"]
        A2CAgent["A2CAgent<br/>algos_torch/a2c_continuous.py<br/>Continuous PPO Agent"]
        DiscreteA2CAgent["DiscreteA2CAgent<br/>algos_torch/a2c_discrete.py<br/>Discrete PPO Agent"]
    end
    
    subgraph "SAC Family"
        SACAgent["SACAgent<br/>algos_torch/sac_agent.py<br/>Soft Actor-Critic Agent"]
    end
    
    subgraph "Supporting Systems"
        SelfPlayManager["SelfPlayManager<br/>algos_torch/self_play_manager.py"]
        CentralValueTrain["CentralValueTrain<br/>algos_torch/central_value.py"]
    end
    
    BaseAlgorithm --> A2CBase
    BaseAlgorithm --> SACAgent
    A2CBase --> ContinuousA2CBase
    A2CBase --> DiscreteA2CBase
    ContinuousA2CBase --> A2CAgent
    DiscreteA2CBase --> DiscreteA2CAgent
    
    A2CBase -.-> SelfPlayManager
    A2CBase -.-> CentralValueTrain
```

Sources: [rl_games/common/a2c_common.py:63-323](), [rl_games/algos_torch/a2c_continuous.py:12-72](), [rl_games/algos_torch/a2c_discrete.py:15-74](), [rl_games/algos_torch/sac_agent.py:21-92]()

## A2C Implementation

The A2C family uses a hierarchical class design with specialized implementations for different action spaces:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `A2CBase` | Core training loop and infrastructure | Experience collection, advantage calculation, multi-GPU support |
| `ContinuousA2CBase` | Continuous action space extensions | Gaussian policy, bounds loss |
| `DiscreteA2CBase` | Discrete action space extensions | Categorical policy, action masking |
| `A2CAgent` | Final continuous implementation | Network building, PPO loss calculation |
| `DiscreteA2CAgent` | Final discrete implementation | Discrete action handling, masked actions |

### Core Training Components

```mermaid
graph LR
    subgraph "Experience Collection"
        PlaySteps["play_steps()<br/>play_steps_rnn()"]
        ExperienceBuffer["ExperienceBuffer<br/>experience.py"]
    end
    
    subgraph "Training Loop"
        TrainEpoch["train_epoch()"]
        CalcGradients["calc_gradients()"]
        ActorLoss["actor_loss_func"]
        CriticLoss["critic_loss"]
    end
    
    subgraph "Policy Updates"
        UpdateLR["update_lr()"]
        TruncateGrads["trancate_gradients_and_step()"]
        Scheduler["AdaptiveScheduler<br/>LinearScheduler<br/>IdentityScheduler"]
    end
    
    PlaySteps --> ExperienceBuffer
    ExperienceBuffer --> TrainEpoch
    TrainEpoch --> CalcGradients
    CalcGradients --> ActorLoss
    CalcGradients --> CriticLoss
    CalcGradients --> TruncateGrads
    UpdateLR --> Scheduler
```

Sources: [rl_games/common/a2c_common.py:751-814](), [rl_games/algos_torch/a2c_continuous.py:93-194](), [rl_games/algos_torch/a2c_discrete.py:121-208]()

### Action Space Handling

The A2C implementation supports three action space types:

**Continuous Actions** ([rl_games/algos_torch/a2c_continuous.py:18-72]())
- Uses Gaussian distributions with learnable mean and standard deviation
- Supports both fixed and learned sigma
- Implements bounds loss for action constraint handling
- Action bounds are applied via `rescale_actions()` function

**Discrete Actions** ([rl_games/algos_torch/a2c_discrete.py:21-74]())
- Uses categorical distributions over discrete action spaces
- Supports action masking via `get_masked_action_values()`
- Handles invalid actions through masking mechanism

**Multi-Discrete Actions** ([rl_games/algos_torch/network_builder.py:288-289]())
- Multiple independent discrete action heads
- Each action dimension has its own categorical distribution

## SAC Implementation

SAC provides an off-policy alternative optimized for continuous control environments:

### SAC Architecture

```mermaid
graph TB
    subgraph "SAC Components"
        SACAgent_class["SACAgent"]
        Actor["Actor Network<br/>Gaussian Policy"]
        Critic["Critic Network<br/>Q-function"]
        CriticTarget["Critic Target<br/>Polyak Averaging"]
        ReplayBuffer["VectorizedReplayBuffer<br/>experience.py"]
    end
    
    subgraph "Training Process"
        UpdateCritic["update_critic()"]
        UpdateActor["update_actor_and_alpha()"]
        SoftUpdate["soft_update_params()"]
        AlphaLoss["Temperature Learning"]
    end
    
    subgraph "Action Processing"
        SquashedNormal["SquashedNormal<br/>sac_helper.py"]
        TanhTransform["TanhTransform<br/>Action Bounds"]
    end
    
    SACAgent_class --> Actor
    SACAgent_class --> Critic
    SACAgent_class --> CriticTarget
    SACAgent_class --> ReplayBuffer
    
    Actor --> SquashedNormal
    SquashedNormal --> TanhTransform
    
    UpdateCritic --> SoftUpdate
    UpdateActor --> AlphaLoss
```

Sources: [rl_games/algos_torch/sac_agent.py:21-350](), [rl_games/algos_torch/sac_helper.py:37-54]()

### SAC Training Loop

The SAC agent follows an off-policy training pattern:

1. **Environment Interaction** ([rl_games/algos_torch/sac_agent.py:443-527]())
   - Collect experiences using current policy
   - Store transitions in replay buffer
   - Support for random exploration during warmup

2. **Policy Updates** ([rl_games/algos_torch/sac_agent.py:337-350]())
   - Sample batch from replay buffer
   - Update critic networks using TD error
   - Update actor using policy gradient
   - Adjust temperature parameter α

3. **Target Network Updates** ([rl_games/algos_torch/sac_agent.py:332-335]())
   - Soft updates using Polyak averaging
   - Configurable update frequency via `critic_tau`

## Self-Play Training

Self-play enables training in competitive environments by managing multiple agent instances:

### Self-Play Components

```mermaid
graph LR
    subgraph "Self-Play System"
        SelfPlayManager_ref["SelfPlayManager<br/>Reference in a2c_common.py"]
        SelfPlayConfig["self_play_config<br/>Configuration"]
    end
    
    subgraph "Agent Management"
        CurrentAgent["Current Training Agent"]
        OpponentPool["Opponent Pool<br/>Previous Versions"]
        Selection["Opponent Selection<br/>Strategy"]
    end
    
    subgraph "Training Integration"
        A2CBaseIntegration["A2CBase Integration<br/>has_self_play_config"]
        TrainingLoop["Modified Training Loop"]
    end
    
    SelfPlayManager_ref --> SelfPlayConfig
    SelfPlayConfig --> CurrentAgent
    SelfPlayConfig --> OpponentPool
    OpponentPool --> Selection
    A2CBaseIntegration --> TrainingLoop
```

Sources: [rl_games/common/a2c_common.py:154-157](), [rl_games/common/a2c_common.py:314-316]()

## Central Value Networks

For multi-agent scenarios, RL Games supports central value functions that have access to global state information:

### Central Value Architecture

The `CentralValueTrain` class ([rl_games/algos_torch/central_value.py:13-290]()) provides:

- **Asymmetric Information**: Critics see global state while actors see local observations
- **Separate Training**: Independent optimization loop for value function
- **Multi-Agent Support**: Handles batching across multiple agents
- **RNN Support**: Maintains recurrent state across training steps

```mermaid
graph TB
    subgraph "Central Value Training"
        CentralValueTrain_class["CentralValueTrain"]
        CentralModel["Central Value Model"]
        CentralOptimizer["Separate Optimizer"]
        CentralDataset["PPODataset<br/>Central Value Data"]
    end
    
    subgraph "Integration"
        A2CIntegration["A2C Integration<br/>has_central_value"]
        StateObservations["Global State Input"]
        ValueOutputs["Centralized Values"]
    end
    
    CentralValueTrain_class --> CentralModel
    CentralValueTrain_class --> CentralOptimizer
    CentralValueTrain_class --> CentralDataset
    
    A2CIntegration --> StateObservations
    StateObservations --> ValueOutputs
```

Sources: [rl_games/algos_torch/central_value.py:13-105](), [rl_games/common/a2c_common.py:141-153]()

## Algorithm Configuration

Each algorithm is configured through YAML files that specify hyperparameters, network architectures, and training settings:

### SAC Configuration Example

```yaml
# From sac_ant.yaml
algo:
  name: sac
model:
  name: soft_actor_critic
network:
  name: soft_actor_critic
  separate: True
  space:
    continuous:
  mlp:
    units: [256, 128, 64]
    activation: relu
config:
  gamma: 0.99
  critic_tau: 0.005
  batch_size: 4096
  replay_buffer_size: 1000000
  learnable_temperature: True
```

### A2C Configuration Patterns

A2C algorithms typically configure:
- **Training Hyperparameters**: Learning rate, clip values, entropy coefficients
- **Network Architecture**: MLP units, CNN layers, RNN components  
- **Environment Settings**: Number of actors, horizon length, value bootstrap
- **Optimization**: Scheduler type, gradient clipping, mixed precision

Sources: [rl_games/configs/brax/sac_ant.yaml:1-45](), [rl_games/configs/mujoco/sac_ant_envpool.yaml:1-48]()

## Learning Rate Scheduling

RL Games provides multiple scheduling strategies implemented in [rl_games/common/schedulers.py:1-58]():

| Scheduler | Purpose | Key Parameters |
|-----------|---------|----------------|
| `IdentityScheduler` | Constant learning rate | None |
| `AdaptiveScheduler` | KL-divergence based adaptation | `kl_threshold` |
| `LinearScheduler` | Linear decay over training | `max_steps`, `min_lr` |

The adaptive scheduler ([rl_games/common/schedulers.py:19-32]()) automatically adjusts learning rates based on KL divergence to maintain training stability.

Sources: [rl_games/common/a2c_common.py:174-198](), [rl_games/common/schedulers.py:35-58]()

---

