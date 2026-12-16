<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 2 Reinforcement Learning Algorithms · fetched 2026-11-13 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/__init__.py](agilerl/algorithms/__init__.py)
- [agilerl/algorithms/cqn.py](agilerl/algorithms/cqn.py)
- [agilerl/algorithms/ddpg.py](agilerl/algorithms/ddpg.py)
- [agilerl/algorithms/dqn.py](agilerl/algorithms/dqn.py)
- [agilerl/algorithms/dqn_rainbow.py](agilerl/algorithms/dqn_rainbow.py)
- [agilerl/algorithms/maddpg.py](agilerl/algorithms/maddpg.py)
- [agilerl/algorithms/matd3.py](agilerl/algorithms/matd3.py)
- [agilerl/algorithms/ppo.py](agilerl/algorithms/ppo.py)
- [agilerl/algorithms/td3.py](agilerl/algorithms/td3.py)
- [docs/api/algorithms/index.rst](docs/api/algorithms/index.rst)
- [docs/api/components/index.rst](docs/api/components/index.rst)
- [docs/api/hpo/index.rst](docs/api/hpo/index.rst)
- [docs/api/networks/index.rst](docs/api/networks/index.rst)

</details>



This document provides an overview of the reinforcement learning algorithms implemented in AgileRL. It covers the different types of algorithms, their characteristics, compatible action spaces, and implementation details. For information on how these algorithms are trained, see [Training Framework](#4).

## Algorithm Classification and Hierarchy

AgileRL implements a diverse set of reinforcement learning algorithms that can be categorized based on their learning approach, action space compatibility, and specialized domains.

```mermaid
graph TD
    subgraph "Algorithm Classification"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> OnPolicy["On-Policy<br>Algorithms"]
        RL --> OffPolicy["Off-Policy<br>Algorithms"]
        RL --> Offline["Offline<br>Algorithms"]
        RL --> MultiAgent["Multi-Agent<br>Algorithms"]
        RL --> Bandits["Contextual<br>Bandits"]
        RL --> LLM["LLM<br>Fine-tuning"]
        
        OnPolicy --> PPO["PPO"]
        OnPolicy --> RecurrentPPO["RecurrentPPO"]
        
        OffPolicy --> DQN["DQN"]
        OffPolicy --> RainbowDQN["Rainbow DQN"]
        OffPolicy --> DDPG["DDPG"]
        OffPolicy --> TD3["TD3"]
        
        Offline --> CQN["CQN"]
        Offline --> ILQL["ILQL"]
        Offline --> BC_LM["BC_LM"]
        
        MultiAgent --> MADDPG["MADDPG"]
        MultiAgent --> MATD3["MATD3"]
        MultiAgent --> IPPO["IPPO"]
        
        Bandits --> NeuralUCB["NeuralUCB"]
        Bandits --> NeuralTS["NeuralTS"]
        
        LLM --> GRPO["GRPO"]
        LLM --> GSPO["GSPO"]
        LLM --> CISPO["CISPO"]
        LLM --> DPO["DPO"]
        LLM --> SFT["SFT"]
        LLM --> LLMPPO["LLMPPO"]
        LLM --> LLMREINFORCE["LLMREINFORCE"]
    end
```

Sources:
- `agilerl/algorithms/__init__.py:6-19`
- `agilerl/algorithms/__init__.py:40-49`

## Action Space Compatibility

Different algorithms in AgileRL are compatible with different types of action spaces. This table shows the compatibility of each algorithm with different action space types:

| Algorithm | Discrete | Continuous (Box) | MultiDiscrete | MultiBinary |
|-----------|:--------:|:----------------:|:-------------:|:-----------:|
| DQN       | ✅       | ❌               | ❌            | ❌          |
| Rainbow DQN| ✅       | ❌               | ❌            | ❌          |
| DDPG      | ❌       | ✅               | ❌            | ❌          |
| TD3       | ❌       | ✅               | ❌            | ❌          |
| PPO       | ✅       | ✅               | ✅            | ✅          |
| RecurrentPPO | ✅       | ✅               | ✅            | ✅          |
| MADDPG    | ✅       | ✅               | ❌            | ❌          |
| MATD3     | ✅       | ✅               | ❌            | ❌          |
| IPPO      | ✅       | ✅               | ✅            | ✅          |
| CQN       | ✅       | ❌               | ❌            | ❌          |
| ILQL      | ✅       | ❌               | ❌            | ❌          |
| BC_LM     | ✅       | ❌               | ❌            | ❌          |
| NeuralUCB | ✅       | ❌               | ❌            | ❌          |
| NeuralTS  | ✅       | ❌               | ❌            | ❌          |
| GRPO      | N/A*     | N/A*             | N/A*          | N/A*        |
| GSPO      | N/A*     | N/A*             | N/A*          | N/A*        |
| CISPO     | N/A*     | N/A*             | N/A*          | N/A*        |
| DPO       | N/A*     | N/A*             | N/A*          | N/A*        |
| SFT       | N/A*     | N/A*             | N/A*          | N/A*        |
| LLMPPO    | N/A*     | N/A*             | N/A*          | N/A*        |
| LLMREINFORCE | N/A*     | N/A*             | N/A*          | N/A*        |

*LLM algorithms (GRPO, GSPO, CISPO, DPO, SFT, LLMPPO, LLMREINFORCE) are specialized for LLM fine-tuning and work with language model token spaces rather than traditional RL action spaces.

Sources:
- `docs/api/algorithms/index.rst:41-84`
- `docs/api/algorithms/index.rst:104-128`
- `agilerl/algorithms/cqn.py:47-48`
- `agilerl/algorithms/ddpg.py:56-58`
- `agilerl/algorithms/dqn.py:49-51`
- `agilerl/algorithms/dqn_rainbow.py:49-50`
- `agilerl/algorithms/ppo.py:62-63`
- `agilerl/algorithms/td3.py:57-58`

## Algorithm Implementation Architecture

The algorithms in AgileRL share a common base architecture structure but differ in their specific implementations. Below is a diagram showing how the core algorithm components relate to each other:

```mermaid
graph TD
    subgraph "Algorithm Implementation Architecture"
        BaseAlgo["SingleAgentAlgorithm/MultiAgentAlgorithm<br>Base Classes"]
        Networks["Neural Networks<br>(Actor, Critic, Value)"]
        Optimizer["Optimizer<br>(OptimizerWrapper)"]
        Memory["Memory Components<br>(ReplayBuffer, RolloutBuffer)"]
        
        BaseAlgo --> Networks
        BaseAlgo --> Optimizer
        BaseAlgo <--> Memory
        
        subgraph "Core Methods"
            GetAction["get_action()"]
            Learn["learn()"]
            SoftUpdate["soft_update()"]
            Test["test()"]
        end
        
        BaseAlgo --> GetAction
        BaseAlgo --> Learn
        BaseAlgo --> SoftUpdate
        BaseAlgo --> Test
    end
```

Sources:
- `agilerl/algorithms/core/`
- `agilerl/algorithms/ddpg.py:143-152`
- `agilerl/algorithms/dqn.py:123-132`
- `agilerl/algorithms/ppo.py:163-167`

## Off-Policy Algorithms

Off-policy algorithms learn from experiences that may have been generated by a different policy than the one being updated. These algorithms typically use a replay buffer to store and sample past experiences. For details, see [Off-Policy Algorithms](#2.1).

### DQN (Deep Q-Network)

DQN is a value-based algorithm that learns the optimal action-value function (Q-function) using neural networks. It uses experience replay and target networks to stabilize learning.

```mermaid
graph TD
    subgraph "DQN Architecture"
        Input["Environment<br>Observation"]
        QNetwork["QNetwork"]
        TargetQNetwork["Target QNetwork"]
        ReplayBuffer["Replay Buffer"]
        
        Input --> QNetwork
        QNetwork --> Action["Action"]
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        BatchExperience --> QNetwork
        BatchExperience --> TargetQNetwork
        QNetwork -->|"polyak_update()"| TargetQNetwork
    end
```

Key features:
- Uses Q-learning with neural networks
- Experience replay buffer to break correlations between consecutive samples
- Target network to provide stable learning targets
- Optional double Q-learning to reduce overestimation bias

Implementation:
- Class: `DQN` in [agilerl/algorithms/dqn.py:43-478]()
- Core methods: `get_action()` [agilerl/algorithms/dqn.py:202-240](), `_update_impl()` [agilerl/algorithms/dqn.py:329-348]()
- Compatible with discrete action spaces only

Sources:
- `agilerl/algorithms/dqn.py`
- `agilerl/utils/algo_utils.py:39`

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an actor-critic, model-free algorithm that extends DQN to work with continuous action spaces. It learns a deterministic policy that directly maps states to actions.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(DeterministicActor)"]
        Critic["Critic Network<br>(ContinuousQNetwork)"]
        TargetActor["Target Actor"]
        TargetCritic["Target Critic"]
        ReplayBuffer["Replay Buffer"]
        ExplNoise["Exploration Noise<br>(O-U Noise or Gaussian)"]
        
        Input --> Actor
        Actor --> ActionWithoutNoise["Action (without noise)"]
        ActionWithoutNoise --> |"Add noise"| Action["Action (with noise)"]
        ExplNoise --> |"Provides"| Action
        
        Input --> Critic
        Action --> Critic
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Actor
        BatchExperience --> Critic
        BatchExperience --> TargetActor
        BatchExperience --> TargetCritic
        
        Actor -->|"polyak_update()"| TargetActor
        Critic -->|"polyak_update()"| TargetCritic
    end
```

Key features:
- Actor-critic architecture with deterministic policy
- Exploration using Ornstein-Uhlenbeck noise or Gaussian noise
- Uses replay buffer and target networks for stability
- Soft updates to target networks

Implementation:
- Class: `DDPG` in [agilerl/algorithms/ddpg.py:50-591]()
- Core methods: `get_action()` [agilerl/algorithms/ddpg.py:291-314](), `learn()` [agilerl/algorithms/ddpg.py:377-452]()
- Compatible with continuous action spaces only

Sources:
- `agilerl/algorithms/ddpg.py`
- `agilerl/utils/algo_utils.py:39`

### TD3 (Twin Delayed Deep Deterministic Policy Gradient)

TD3 is an extension of DDPG that addresses overestimation bias by using twin critics, target policy smoothing, and delayed policy updates.

```mermaid
graph TD
    subgraph "TD3 Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(DeterministicActor)"]
        Critic1["Critic Network 1<br>(ContinuousQNetwork)"]
        Critic2["Critic Network 2<br>(ContinuousQNetwork)"]
        TargetActor["Target Actor"]
        TargetCritic1["Target Critic 1"]
        TargetCritic2["Target Critic 2"]
        ReplayBuffer["Replay Buffer"]
        ExplNoise["Exploration Noise"]
        
        Input --> Actor
        Actor --> ActionWithoutNoise["Action (without noise)"]
        ActionWithoutNoise --> |"Add noise"| Action["Action (with noise)"]
        ExplNoise --> |"Provides"| Action
        
        Input --> Critic1
        Input --> Critic2
        Action --> Critic1
        Action --> Critic2
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Actor
        BatchExperience --> Critic1
        BatchExperience --> Critic2
        BatchExperience --> TargetActor
        BatchExperience --> TargetCritic1
        BatchExperience --> TargetCritic2
        
        Actor -->|"Delayed<br>polyak_update()"| TargetActor
        Critic1 -->|"polyak_update()"| TargetCritic1
        Critic2 -->|"polyak_update()"| TargetCritic2
    end
```

Key features:
- Twin critics to reduce overestimation bias
- Delayed policy updates (actor updates less frequently than critics)
- Target policy smoothing by adding noise to target actions
- Uses replay buffer and target networks like DDPG

Implementation:
- Class: `TD3` in [agilerl/algorithms/td3.py:50-651]()
- Core methods: `get_action()` [agilerl/algorithms/td3.py:346-369](), `learn()` [agilerl/algorithms/td3.py:399-486]()
- Compatible with continuous action spaces only

Sources:
- `agilerl/algorithms/td3.py`
- `agilerl/utils/algo_utils.py:39`

### Rainbow DQN

Rainbow DQN combines multiple improvements to DQN, including distributional RL, prioritized experience replay, dueling networks, multi-step learning, and noisy networks.

```mermaid
graph TD
    subgraph "Rainbow DQN Architecture"
        Input["Environment<br>Observation"]
        RainbowQNetwork["RainbowQNetwork<br>(with distributional output)"]
        TargetRainbowQNetwork["Target RainbowQNetwork"]
        PriorityReplayBuffer["Prioritized Replay Buffer"]
        
        Input --> RainbowQNetwork
        RainbowQNetwork --> Action["Action"]
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> PriorityReplayBuffer
        PriorityReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> RainbowQNetwork
        BatchExperience --> TargetRainbowQNetwork
        
        RainbowQNetwork -->|"polyak_update()"| TargetRainbowQNetwork
        
        QDistribution["Q-Value Distribution<br>(num_atoms)"] --> RainbowQNetwork
        NoisyLayers["Noisy Network Layers"] --> RainbowQNetwork
    end
```

Key features:
- Distributional RL (C51) to model the distribution of returns
- Prioritized experience replay to focus on important transitions
- Noisy networks for exploration without explicit epsilon-greedy
- Multi-step learning for better bootstrapping

Implementation:
- Class: `RainbowDQN` in [agilerl/algorithms/dqn_rainbow.py:42-593]()
- Core methods: `get_action()` [agilerl/algorithms/dqn_rainbow.py:233-273](), `learn()` [agilerl/algorithms/dqn_rainbow.py:358-454]()
- Compatible with discrete action spaces only

Sources:
- `agilerl/algorithms/dqn_rainbow.py`
- `agilerl/utils/algo_utils.py:39`

## On-Policy Algorithms

On-policy algorithms learn directly from recent experiences generated by the current policy. These algorithms typically collect experiences in batches and update the policy based on those specific batches. For details, see [On-Policy Algorithms](#2.2).

### PPO (Proximal Policy Optimization)

PPO is a policy gradient method that uses a surrogate objective function with clipped probability ratios to constrain policy updates, preventing too large policy changes.

```mermaid
graph TD
    subgraph "PPO Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(StochasticActor)"]
        Critic["Critic Network<br>(ValueNetwork)"]
        
        Input --> Actor
        Input --> Critic
        
        Actor --> ActionDistribution["Action Distribution<br>(Policy)"]
        ActionDistribution --> Action["Sampled Action"]
        ActionDistribution --> LogProb["Log Probability"]
        
        Critic --> StateValue["State Value V(s)"]
        
        ExperienceWithReward["Experience<br>(s, a, r, s', log_prob)"] --> BatchExperiences["Batch Experiences<br>(Trajectory)"]
        
        BatchExperiences --> |"Compute GAE<br>Advantages"| ProcessedExperiences["Processed Experiences<br>with Advantages"]
        
        ProcessedExperiences --> Actor
        ProcessedExperiences --> Critic
    end
```

Key features:
- Clipped surrogate objective to constrain policy updates
- Generalized Advantage Estimation (GAE) for variance reduction
- Multiple epochs of minibatch updates on the same trajectory
- Supports both discrete and continuous action spaces
- Optionally shares encoder parameters between actor and critic

Implementation:
- Class: `PPO` in [agilerl/algorithms/ppo.py:56-1263]()
- Core methods: `get_action()` [agilerl/algorithms/ppo.py:321-362](), `learn()` [agilerl/algorithms/ppo.py:364-495]()
- Compatible with all action space types (Discrete, Box, MultiDiscrete, MultiBinary)

Sources:
- `agilerl/algorithms/ppo.py`

## Multi-Agent Algorithms

Multi-agent algorithms extend single-agent algorithms to environments with multiple learning agents. AgileRL implements several multi-agent variants. For details, see [Multi-Agent Algorithms](#2.3).

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings, where each agent has its own actor but uses critics that consider the joint observations and actions of all agents.

```mermaid
graph TD
    subgraph "MADDPG Architecture"
        JointObs["Joint Observations<br>from all agents"]
        Agent1Actor["Agent 1<br>Actor Network"]
        Agent2Actor["Agent 2<br>Actor Network"]
        AgentNActor["Agent N<br>Actor Network"]
        
        Critic1["Critic 1<br>for Agent 1"]
        Critic2["Critic 2<br>for Agent 2"]
        CriticN["Critic N<br>for Agent N"]
        
        JointObs --> Agent1Actor
        JointObs --> Agent2Actor
        JointObs --> AgentNActor
        
        Agent1Actor --> Action1["Action 1"]
        Agent2Actor --> Action2["Action 2"]
        AgentNActor --> ActionN["Action N"]
        
        JointObs --> Critic1
        JointObs --> Critic2
        JointObs --> CriticN
        
        Action1 --> Critic1
        Action2 --> Critic1
        ActionN --> Critic1
        
        Action1 --> Critic2
        Action2 --> Critic2
        ActionN --> Critic2
        
        Action1 --> CriticN
        Action2 --> CriticN
        ActionN --> CriticN
        
        ReplayBuffer["Multi-Agent<br>Replay Buffer"]
        
        JointExperience["Joint Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Agent1Actor
        BatchExperience --> Agent2Actor
        BatchExperience --> AgentNActor
        BatchExperience --> Critic1
        BatchExperience --> Critic2
        BatchExperience --> CriticN
    end
```

Key features:
- Each agent has its own actor network for decentralized execution
- Centralized critics consider joint observations and actions
- Extends DDPG to multi-agent settings
- Uses a multi-agent replay buffer

Implementation:
- Class: `MADDPG` in [agilerl/algorithms/maddpg.py:61-1008]()
- Core methods: `get_action()` [agilerl/algorithms/maddpg.py:405-508](), `learn()` [agilerl/algorithms/maddpg.py:543-633]()
- Supports discrete and continuous action spaces

Sources:
- `agilerl/algorithms/maddpg.py`

### MATD3 (Multi-Agent Twin Delayed DDPG)

MATD3 extends TD3 to multi-agent settings with twin critics for each agent and delayed policy updates.

```mermaid
graph TD
    subgraph "MATD3 Architecture"
        JointObs["Joint Observations<br>from all agents"]
        Agent1Actor["Agent 1<br>Actor Network"]
        Agent2Actor["Agent 2<br>Actor Network"]
        AgentNActor["Agent N<br>Actor Network"]
        
        Critic1A["Critic 1A<br>for Agent 1"]
        Critic1B["Critic 1B<br>for Agent 1"]
        
        Critic2A["Critic 2A<br>for Agent 2"]
        Critic2B["Critic 2B<br>for Agent 2"]
        
        CriticNA["Critic NA<br>for Agent N"]
        CriticNB["Critic NB<br>for Agent N"]
        
        JointObs --> Agent1Actor
        JointObs --> Agent2Actor
        JointObs --> AgentNActor
        
        Agent1Actor --> Action1["Action 1"]
        Agent2Actor --> Action2["Action 2"]
        AgentNActor --> ActionN["Action N"]
        
        JointActions["Joint Actions"] --> Critic1A
        JointActions --> Critic1B
        JointActions --> Critic2A
        JointActions --> Critic2B
        JointActions --> CriticNA
        JointActions --> CriticNB
        
        JointObs --> Critic1A
        JointObs --> Critic1B
        JointObs --> Critic2A
        JointObs --> Critic2B
        JointObs --> CriticNA
        JointObs --> CriticNB
        
        Action1 --> JointActions
        Action2 --> JointActions
        ActionN --> JointActions
        
        DelayedUpdate["Delayed Policy<br>Updates"] --> Agent1Actor
        DelayedUpdate --> Agent2Actor
        DelayedUpdate --> AgentNActor
    end
```

Key features:
- Twin critics for each agent to reduce overestimation bias
- Delayed policy updates like TD3
- Centralized critics with joint observations and actions
- Decentralized execution with individual actor networks

Implementation:
- Class: `MATD3` in [agilerl/algorithms/matd3.py:62-1093]()
- Similar structure to MADDPG but with twin critics and delayed updates
- Supports discrete and continuous action spaces

Sources:
- `agilerl/algorithms/matd3.py`

## Offline Algorithms

Offline algorithms are designed to learn from pre-collected datasets without additional environment interaction during training. For details, see [Offline Algorithms](#2.4).

### CQN (Conservative Q-Learning)

CQN addresses the overestimation issue in offline RL by learning conservative Q-functions that lower-bound the true value. AgileRL implements CQN, which is CQL applied to DQN.

```mermaid
graph TD
    subgraph "CQN Architecture"
        Input["Environment<br>Observation"]
        QNetwork["QNetwork"]
        TargetQNetwork["Target QNetwork"]
        OfflineBuffer["Offline Dataset/<br>Replay Buffer"]
        
        Input --> QNetwork
        QNetwork --> Action["Action"]
        
        OfflineBuffer --> BatchExperience["Batch Experience"]
        BatchExperience --> QNetwork
        BatchExperience --> TargetQNetwork
        
        QNetwork -->|"polyak_update()"| TargetQNetwork
        
        ConservativeRegularization["Conservative<br>Regularization Term"] --> QNetwork
    end
```

Key features:
- Conservative value function estimation
- Additional regularization term to penalize overestimation
- Learns from offline datasets without environment interaction
- Can be applied to different base algorithms (CQN is CQL + DQN)

Implementation:
- Class: `CQN` in [agilerl/algorithms/cqn.py:40-362]()
- Core methods: `get_action()` [agilerl/algorithms/cqn.py:162-210](), `learn()` [agilerl/algorithms/cqn.py:212-262]()
- Compatible with discrete action spaces

Sources:
- `agilerl/algorithms/cqn.py`
- `agilerl/utils/algo_utils.py:39`

## Contextual Bandits

Contextual bandits are a simplified form of reinforcement learning where an agent chooses an action based on the current context (observation) and receives an immediate reward, without considering future states. For details, see [Contextual Bandits](#2.5).

## LLM Fine-tuning Algorithms

AgileRL also includes algorithms specifically designed for fine-tuning Large Language Models (LLMs) using reinforcement learning from human feedback (RLHF) or other preference-based learning methods. These algorithms operate on token spaces rather than traditional environment action spaces. For details, see [LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)](#3.1).

## Algorithm Selection Guide

Choosing the right algorithm depends on your environment's characteristics and requirements. Here's a guide to help with algorithm selection:

```mermaid
flowchart TD
    Start["Start"] --> ActionSpaceQ["What type of Action<br>Space is in your<br>environment?"]
    
    ActionSpaceQ --> Discrete["Discrete"]
    ActionSpaceQ --> Continuous["Continuous"]
    ActionSpaceQ --> Complex["MultiDiscrete/MultiBinary"]
    ActionSpaceQ --> LLMToken["LLM Token Space"]
    
    Discrete --> OffPolicyQ["On-policy or<br>Off-policy?"]
    Continuous --> OffPolicyQ2["On-policy or<br>Off-policy?"]
    Complex --> PPO_RecurrentPPO["PPO / RecurrentPPO"]
    LLMToken --> LLMAlgo["LLM Algorithms"]
    
    OffPolicyQ --> OffPolicy["Off-policy"]
    OffPolicyQ --> OnPolicy["On-policy"]
    
    OffPolicyQ2 --> OffPolicy2["Off-policy"]
    OffPolicyQ2 --> OnPolicy2["On-policy"]
    
    OnPolicy --> PPO_RecurrentPPO
    OnPolicy2 --> PPO_RecurrentPPO
    
    OffPolicy --> AdvancedFeaturesQ["Need advanced<br>features?"]
    OffPolicy2 --> ExplorationStabilityQ["Prioritize exploration<br>or stability?"]
    
    AdvancedFeaturesQ --> Yes["Yes"] --> RainbowDQN
    AdvancedFeaturesQ --> No["No"] --> DQN
    
    ExplorationStabilityQ --> Exploration["Exploration"] --> DDPG
    ExplorationStabilityQ --> Stability["Stability"] --> TD3
    
    MultiAgentQ["Multi-agent<br>environment?"] --> MultiAgent["Yes"]
    MultiAgentQ --> SingleAgent["No"]
    
    MultiAgent --> ActionSpaceMAQ["Action<br>Space?"]
    ActionSpaceMAQ --> DiscreteMA["Discrete"] --> IPPO
    ActionSpaceMAQ --> ContinuousMA["Continuous"] --> MADDPGORMATD3["MADDPG or MATD3"]
    ActionSpaceMAQ --> ComplexMA["MultiDiscrete/MultiBinary"] --> IPPO
    
    OfflineQ["Learning from<br>offline dataset?"] --> Offline["Yes"] --> OfflineAlgos["CQN / ILQL / BC_LM"]
    OfflineQ --> Online["No"] --> MultiAgentQ
    
    LLMAlgo --> GRPO_GSPO_CISPO_DPO_SFT_LLMPPO_LLMREINFORCE["GRPO / GSPO / CISPO / DPO / SFT / LLMPPO / LLMREINFORCE"]
    
    SingleAgent --> OfflineQ
```

This guide should help users select the appropriate algorithm based on their environment's characteristics, such as action space type, learning approach preference, and whether they're dealing with a multi-agent setting or offline data.

Sources:
- `agilerl/algorithms/__init__.py`
- `docs/api/algorithms/index.rst`

## Common Base Architecture

All reinforcement learning algorithms in AgileRL inherit from base classes that provide common functionality. The single-agent algorithms inherit from `SingleAgentAlgorithm`, while multi-agent algorithms inherit from `MultiAgentAlgorithm`.

```mermaid
classDiagram
    class SingleAgentAlgorithm {
        +observation_space
        +action_space
        +device
        +accelerator
        +name
        +get_action()
        +learn()
        +test()
        +set_training_mode()
        +soft_update()
        +save_checkpoint()
        +load()
    }
    
    class MultiAgentAlgorithm {
        +observation_spaces
        +action_spaces
        +agent_ids
        +device
        +accelerator
        +name
        +get_action()
        +learn()
        +test()
        +set_training_mode()
        +soft_update()
        +save_checkpoint()
        +load()
    }
    
    class DQN {
        +actor
        +actor_target
        +batch_size
        +lr
        +gamma
        +tau
        +double
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    class DDPG {
        +actor
        +actor_target
        +critic
        +critic_target
        +batch_size
        +lr_actor
        +lr_critic
        +gamma
        +tau
        +action_noise()
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    class PPO {
        +actor
        +critic
        +batch_size
        +lr
        +gamma
        +gae_lambda
        +clip_coef
        +ent_coef
        +vf_coef
        +get_action()
        +learn()
        +test()
    }
    
    class MADDPG {
        +actors
        +actor_targets
        +critics
        +critic_targets
        +batch_size
        +lr_actor
        +lr_critic
        +gamma
        +tau
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    SingleAgentAlgorithm <|-- DQN
    SingleAgentAlgorithm <|-- DDPG
    SingleAgentAlgorithm <|-- PPO
    SingleAgentAlgorithm <|-- TD3
    SingleAgentAlgorithm <|-- RainbowDQN
    SingleAgentAlgorithm <|-- CQN
    MultiAgentAlgorithm <|-- MADDPG
    MultiAgentAlgorithm <|-- MATD3
```

Sources:
- `agilerl/algorithms/core/`
- `agilerl/algorithms/dqn.py`
- `agilerl/algorithms/ddpg.py`
- `agilerl/algorithms/ppo.py`
- `agilerl/algorithms/td3.py`
- `agilerl/algorithms/maddpg.py`
- `agilerl/algorithms/matd3.py`
- `agilerl/algorithms/dqn_rainbow.py`
- `agilerl/algorithms/cqn.py`

## Summary

This page has provided an overview of the reinforcement learning algorithms implemented in AgileRL, including their classification, action space compatibility, architecture, and implementation details. The algorithms range from standard off-policy methods like DQN and DDPG to on-policy methods like PPO, as well as specialized algorithms for multi-agent settings, offline learning, and LLM fine-tuning.

Each algorithm is designed with a similar structure, inheriting from base classes that provide common functionality, but with specific implementations tailored to their unique characteristics. The modular design allows for easy extension and customization of algorithms for different environments and requirements.

For more information on how to train these algorithms, see [Training Framework](#4). For details on evolutionary hyperparameter optimization, see [Evolutionary Hyperparameter Optimization](#5).

---

