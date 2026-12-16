<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 3 Agent Components · fetched 2026-12-07 -->

# Agent Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/sac.py](agent/sac.py)

</details>



This page provides an overview of the core components that make up the Soft Actor-Critic (SAC) agent in this implementation. For specific details about individual components, see [Actor Network](#3.1), [Critic Network](#3.2), and [Temperature Parameter](#3.3).

## Overview

The SAC agent is composed of several interrelated components that work together to implement the Soft Actor-Critic algorithm. The agent architecture follows the actor-critic reinforcement learning paradigm, with additional mechanisms specific to SAC such as the temperature parameter (α) that controls the trade-off between exploration and exploitation.

```mermaid
graph TD
    subgraph "SAC Agent"
        Actor["Actor Network\n(DiagGaussianActor)"]
        Critic["Critic Network\n(DoubleQCritic)"]
        TargetCritic["Target Critic Network\n(DoubleQCritic copy)"]
        Alpha["Temperature Parameter\n(alpha)"]
        
        ActorOpt["Actor Optimizer"]
        CriticOpt["Critic Optimizer"]
        AlphaOpt["Alpha Optimizer"]
    end
    
    Actor --- ActorOpt
    Critic --- CriticOpt
    Alpha --- AlphaOpt
    Critic -..-> |"Soft Update\n(tau)"| TargetCritic
    
    Environment["Environment"] --> |"State"| Actor
    Actor --> |"Action Distribution"| ActionSample["Action Sampling"]
    ActionSample --> |"Action"| Environment
    
    ReplayBuffer["Replay Buffer"] --> |"Experience Batch"| Learning["Learning Process"]
    Learning --> Actor
    Learning --> Critic
    Learning --> Alpha
    
    style Actor fill:#f5f5f5
    style Critic fill:#f5f5f5
    style TargetCritic fill:#f5f5f5
    style Alpha fill:#f5f5f5
```

Sources: [agent/sac.py:13-145]()

## Core Components

The SAC agent consists of the following key components:

1. **Actor Network**: Implements the policy that maps states to action distributions
2. **Critic Network**: Implements the Q-function that estimates state-action values
3. **Target Critic Network**: Stable copy of the critic used for learning target values
4. **Temperature Parameter (α)**: Controls the balance between maximizing rewards and entropy

Let's examine each of these components in more detail:

### Actor Network

The actor network implements a stochastic policy that outputs a probability distribution over actions. In this implementation, it's a diagonal Gaussian distribution where the network outputs the mean and standard deviation for each action dimension.

**Key characteristics:**
- Instantiated via Hydra configuration ([agent/sac.py:36]())
- Produces a distribution over actions rather than deterministic actions
- Supports both sampling actions and extracting mean actions
- Includes methods for calculating log probabilities and entropy

### Critic Network

The SAC implementation uses a double Q-network architecture for the critic, consisting of two separate Q-networks that help reduce overestimation bias.

**Key characteristics:**
- Instantiated via Hydra configuration ([agent/sac.py:31-33]())
- Comprises two separate Q-networks (Q1 and Q2)
- Both networks estimate Q-values for state-action pairs
- The minimum Q-value between Q1 and Q2 is used for updates

### Target Critic Network

The target critic network is a copy of the critic network that is updated slowly via soft updates. It provides stable target values for learning.

**Key characteristics:**
- Initialized as a copy of the critic network ([agent/sac.py:34]())
- Updated using soft update with parameter τ ([agent/sac.py:143-144]())
- Updated at a fixed frequency defined by `critic_target_update_frequency`

### Temperature Parameter (α)

The temperature parameter α controls the entropy regularization term in the SAC objective. Higher values encourage more exploration, while lower values focus more on exploitation.

**Key characteristics:**
- Initialized with a provided value ([agent/sac.py:38]())
- Can be fixed or learnable based on configuration ([agent/sac.py:29]())
- When learnable, it's automatically adjusted to maintain a target entropy level
- Accessed through a property that converts log_alpha to alpha ([agent/sac.py:64-66]())

Sources: [agent/sac.py:31-54](), [agent/sac.py:64-66]()

## Component Interaction Diagram

The following diagram shows how the components interact during the learning process:

```mermaid
sequenceDiagram
    participant RB as "Replay Buffer"
    participant SAC as "SAC Agent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    participant Target as "Target Critic"
    participant Alpha as "Temperature (α)"
    
    RB ->> SAC: Sample batch of experiences
    Note over SAC: update() method
    
    SAC ->> SAC: update_critic()
    
    SAC ->> Actor: Forward next states
    Actor ->> SAC: Return action distributions
    SAC ->> SAC: Sample next actions & log probs
    
    SAC ->> Target: Forward next states & actions
    Target ->> SAC: Return target Q-values
    
    Note over SAC: Calculate target value with entropy bonus
    
    SAC ->> Critic: Forward current states & actions
    Critic ->> SAC: Return current Q-values
    
    Note over SAC: Calculate critic loss & update
    
    SAC ->> Critic: Update weights
    
    Note over SAC: Actor & alpha update (periodic)
    
    alt Actor update frequency reached
        SAC ->> Actor: Forward states
        Actor ->> SAC: Return action distributions
        SAC ->> Critic: Forward states & sampled actions
        Critic ->> SAC: Return Q-values
        Note over SAC: Calculate actor loss
        SAC ->> Actor: Update weights
        
        alt Learnable temperature
            Note over SAC: Calculate alpha loss
            SAC ->> Alpha: Update value
        end
    end
    
    alt Target update frequency reached
        SAC ->> Target: Soft update from critic
    end
```

Sources: [agent/sac.py:130-144]()

## Component Initialization and Configuration

The SAC agent is initialized with a comprehensive set of parameters that configure its components:

```mermaid
graph LR
    subgraph "Configuration Parameters"
        obs_dim["Observation Dimension"]
        action_dim["Action Dimension"]
        action_range["Action Range"]
        device["Device (CPU/GPU)"]
        
        subgraph "Network Configurations"
            critic_cfg["Critic Configuration"]
            actor_cfg["Actor Configuration"]
        end
        
        subgraph "Learning Parameters"
            discount["Discount Factor"]
            init_temperature["Initial Temperature"]
            learnable_temperature["Learnable Temperature Flag"]
        end
        
        subgraph "Optimizer Settings"
            alpha_lr["Alpha Learning Rate"]
            alpha_betas["Alpha Betas"]
            actor_lr["Actor Learning Rate"]
            actor_betas["Actor Betas"]
            critic_lr["Critic Learning Rate"]
            critic_betas["Critic Betas"]
        end
        
        subgraph "Update Settings"
            actor_update_frequency["Actor Update Frequency"]
            critic_tau["Critic Tau"]
            critic_target_update_frequency["Target Update Frequency"]
            batch_size["Batch Size"]
        end
    end
    
    Configuration --> SACAgent["SACAgent Class"]
    
    subgraph "Component Initialization"
        SACAgent --> Actor["Actor Network"]
        SACAgent --> Critic["Critic Network"]
        SACAgent --> TargetCritic["Target Critic"]
        SACAgent --> Alpha["Temperature Parameter"]
        SACAgent --> Optimizers["Optimizers"]
    end
    
    critic_cfg -..-> Critic
    actor_cfg -..-> Actor
    
    Critic -..-> TargetCritic
    
    init_temperature -..-> Alpha
    learnable_temperature -..-> Alpha
    
    alpha_lr -..-> Optimizers
    actor_lr -..-> Optimizers
    critic_lr -..-> Optimizers
```

Sources: [agent/sac.py:13-56]()

## Key Methods and Their Roles

The SAC agent implements several key methods that define how components interact:

| Method | Description | Key Components Used |
|--------|-------------|---------------------|
| `act(obs, sample=False)` | Selects an action given an observation | Actor |
| `update_critic(...)` | Updates critic networks using TD learning | Critic, Target Critic, Actor |
| `update_actor_and_alpha(...)` | Updates actor and temperature parameter | Actor, Critic, Alpha |
| `update(...)` | Main update method that orchestrates the learning process | All components |

### Action Selection Process

```mermaid
flowchart TD
    Start["act(obs, sample)"] --> ProcessObs["Convert observation to tensor"]
    ProcessObs --> ForwardActor["Forward through actor network\nself.actor(obs)"]
    ForwardActor --> Distribution["Get action distribution"]
    
    Distribution --> Decision{"sample parameter?"}
    Decision -- "True" --> SampleAction["Sample from distribution\ndist.sample()"]
    Decision -- "False" --> MeanAction["Take distribution mean\ndist.mean"]
    
    SampleAction --> ClampAction["Clamp action to valid range"]
    MeanAction --> ClampAction
    
    ClampAction --> ReturnAction["Return action as numpy array"]
    ReturnAction --> End["End"]
```

Sources: [agent/sac.py:68-75]()

### Critic Update Process

The critic is updated using temporal difference (TD) learning. The process involves:

1. Computing target Q-values using the target critic network and actor
2. Computing current Q-values using the critic network
3. Calculating the TD error as the difference between target and current Q-values
4. Updating the critic network to minimize this error

```mermaid
flowchart TD
    Start["update_critic(...)"] --> GetNextAction["Get next actions from actor\ndist = self.actor(next_obs)"]
    GetNextAction --> SampleAction["Sample actions\nnext_action = dist.rsample()"]
    SampleAction --> CalcLogProb["Calculate log probabilities\nlog_prob = dist.log_prob(next_action)"]
    
    CalcLogProb --> GetTargetQ["Get target Q-values\ntarget_Q1, target_Q2 = self.critic_target(next_obs, next_action)"]
    GetTargetQ --> CalcTargetV["Calculate target value\ntarget_V = min(Q1,Q2) - alpha * log_prob"]
    CalcTargetV --> CalcTargetQ["Calculate target Q\ntarget_Q = reward + discount * target_V"]
    
    CalcTargetQ --> GetCurrentQ["Get current Q-values\ncurrent_Q1, Q2 = self.critic(obs, action)"]
    GetCurrentQ --> CalcLoss["Calculate critic loss\nF.mse_loss(Q1, target_Q) + F.mse_loss(Q2, target_Q)"]
    
    CalcLoss --> Optimize["Optimize critic\nself.critic_optimizer.step()"]
    Optimize --> End["End"]
```

Sources: [agent/sac.py:77-99]()

### Actor and Alpha Update Process

The actor is updated to maximize expected Q-values while also maximizing entropy (weighted by alpha):

```mermaid
flowchart TD
    Start["update_actor_and_alpha(...)"] --> GetDist["Get action distribution\ndist = self.actor(obs)"]
    GetDist --> SampleAction["Sample actions\naction = dist.rsample()"]
    SampleAction --> CalcLogProb["Calculate log probabilities\nlog_prob = dist.log_prob(action)"]
    
    CalcLogProb --> GetQ["Get Q-values\nactor_Q1, actor_Q2 = self.critic(obs, action)"]
    GetQ --> MinQ["Take minimum Q-value\nactor_Q = min(Q1, Q2)"]
    
    MinQ --> CalcLoss["Calculate actor loss\nactor_loss = (alpha * log_prob - actor_Q).mean()"]
    CalcLoss --> UpdateActor["Update actor\nself.actor_optimizer.step()"]
    
    UpdateActor --> CheckLearnable{"learnable_temperature?"}
    CheckLearnable -- "True" --> CalcAlphaLoss["Calculate alpha loss\nalpha_loss = (alpha * (-log_prob - target_entropy)).mean()"]
    CalcAlphaLoss --> UpdateAlpha["Update alpha\nself.log_alpha_optimizer.step()"]
    
    CheckLearnable -- "False" --> End["End"]
    UpdateAlpha --> End
```

Sources: [agent/sac.py:101-128]()

## Conclusion

The SAC agent is composed of interrelated components that work together to implement the Soft Actor-Critic algorithm. The actor network learns a stochastic policy, the critic network estimates Q-values, and the temperature parameter balances exploration and exploitation. These components are updated through carefully designed update rules that balance policy improvement with entropy maximization.

For more detailed information about specific components, refer to the dedicated pages on [Actor Network](#3.1), [Critic Network](#3.2), and [Temperature Parameter](#3.3).

---

