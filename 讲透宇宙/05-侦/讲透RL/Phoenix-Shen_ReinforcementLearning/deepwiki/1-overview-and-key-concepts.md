<!-- source: DeepWiki mcp.deepwiki.com · repo Phoenix-Shen/ReinforcementLearning · page 1 Overview and Key Concepts · fetched 2026-12-07 -->

# Overview and Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



This page provides an introduction to the reinforcement learning repository, explains its purpose, and defines key terminology used throughout the implementations. The repository contains a comprehensive collection of reinforcement learning algorithms ranging from fundamental techniques like Q-learning and SARSA to advanced methods like PPO, SAC, and MADDPG.

For detailed information about repository organization, see [Repository Organization](#1.2).

## Reinforcement Learning Framework

Reinforcement learning is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. The agent takes actions, receives feedback in the form of rewards, and adjusts its behavior to maximize cumulative reward.

```mermaid
flowchart LR
    Agent["Agent"] -->|"Action (a)"| Environment["Environment"]
    Environment -->|"State (s), Reward (r)"| Agent
    Agent -->|"Policy π(a|s)"| Decision["Decision making"]
    Agent -->|"Updates"| ValueFunction["Value functions"]
```

Sources: [readme.md:66-108]()

## Key Terminology and Concepts

The repository uses consistent terminology across all implementations:

| Symbol | Meaning |
|--------|---------|
| s ∈ S | State from state space |
| a ∈ A | Action from action space |
| r ∈ R | Reward |
| S_t, A_t, R_t | State, action, and reward at time t (uppercase for random variables) |
| γ | Discount factor for future rewards |
| U_t (or G_t) | Return (discounted future rewards): U_t = R_t + γR_{t+1} + γ²R_{t+2} + ... |
| P(s',r\|s,a) | Transition probability |
| π(a\|s) | Stochastic policy |
| μ(s) | Deterministic policy |
| V(s) | State-value function |
| Q(s,a) | Action-value function |
| A(s,a) | Advantage function: A(s,a) = Q(s,a) - V(s) |

Sources: [readme.md:44-65]()

## Markov Decision Processes (MDPs)

Almost all reinforcement learning problems can be described as Markov Decision Processes (MDPs). The Markov property states that the future depends only on the current state, not on the history of states.

```mermaid
flowchart LR
    State["Current State (s_t)"] -->|"Action (a_t)"| NextState["Next State (s_{t+1})"]
    Action["Action selection\nπ(a_t|s_t)"] -->|"Influences"| Transition["State transition\nP(s_{t+1}|s_t,a_t)"]
    Transition -->|"Generates"| NextState
    Transition -->|"Produces"| Reward["Reward (r_t)"]
    NextState -->|"New state"| ValueUpdate["Update value estimates"]
    Reward -->|"Feedback"| ValueUpdate
```

Sources: [readme.md:68-70]()

## Algorithm Categories

The repository organizes implementations into four main categories:

```mermaid
flowchart TD
    RL["Reinforcement Learning Algorithms"]
    
    VB["Value-Based Methods"]
    PB["Policy-Based Methods"]
    AC["Actor-Critic Methods"]
    Multi["Multi-Agent Methods"]
    
    RL --> VB
    RL --> PB
    RL --> AC
    RL --> Multi
    
    VB --> Q["Q-Learning"]
    VB --> S["SARSA"]
    VB --> DQN["Deep Q-Network"]
    DQN --> DDQN["Double DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    DQN --> DQN_PER["DQN with PER"]
    
    PB --> PG["Policy Gradient"]
    PB --> TRPO["TRPO"]
    PB --> PPO["Proximal Policy Optimization"]
    PPO --> DPPO["Distributed PPO"]
    
    AC --> A2C["Advantage Actor-Critic"]
    AC --> ACER["Actor-Critic with Experience Replay"]
    AC --> DDPG["Deep Deterministic Policy Gradient"]
    AC --> TD3["Twin Delayed DDPG"]
    AC --> SAC["Soft Actor-Critic"]
    
    Multi --> MADDPG["Multi-Agent DDPG"]
```

Sources: [readme.md:15-40]()

### Value-Based Methods

Value-based methods learn a value function that estimates the expected return from each state or state-action pair. The policy is then derived from this value function.

Key implementations:
- **Q-Learning**: Tabular method that learns action-value function Q(s,a)
- **SARSA**: On-policy TD control algorithm
- **DQN**: Uses neural networks to approximate Q-values
- **Dueling DQN**: Separates state-value and advantage functions
- **Prioritized Experience Replay**: Samples important transitions more frequently

Sources: [readme.md:176-520]()

### Policy-Based Methods

Policy-based methods directly learn a policy function π(a|s) that maps states to action probabilities without using a value function as an intermediary.

Key implementations:
- **Policy Gradient**: Uses gradient ascent to optimize policy
- **TRPO**: Uses trust region constraint for stable policy updates
- **PPO**: Simplifies TRPO with clipped surrogate objective

Sources: [readme.md:521-641](), [ProximalPolicyOptimization(PPO)/readme.md:1-69]()

### Actor-Critic Methods

Actor-critic methods combine value-based and policy-based approaches, maintaining both a policy (actor) and a value function (critic).

Key implementations:
- **A2C**: Advantage Actor-Critic reduces variance with baseline
- **DDPG**: Handles continuous action spaces with deterministic policy gradient
- **TD3**: Addresses overestimation bias with twin critics
- **SAC**: Maximizes both return and entropy for exploration

Sources: [readme.md:642-1033]()

### Multi-Agent Methods

Multi-agent methods extend reinforcement learning to environments with multiple interacting agents.

Key implementations:
- **MADDPG**: Extension of DDPG for multi-agent environments

Sources: [readme.md:38-39]()

## Common Architecture Components

Despite algorithm diversity, many implementations share architectural components:

```mermaid
flowchart TD
    subgraph "RL_Implementation"
        Agent["Agent"]
        Environment["Environment Interface"]
        Networks["Neural Networks"]
        Memory["Experience Storage"]
        Training["Training Loop"]
    end
    
    subgraph "Networks"
        Policy["PolicyNetwork"]
        Value["ValueNetwork"]
        Actor["ActorNetwork"]
        Critic["CriticNetwork"]
        QNetwork["QNetwork"]
    end
    
    subgraph "Memory"
        Buffer["ReplayBuffer"]
        PER["PrioritizedExperienceReplay"]
        HER["HindsightExperienceReplay"]
    end
    
    Agent --> Networks
    Agent --> Memory
    Agent <--> Environment
    
    Networks --> Policy
    Networks --> Value
    Networks --> Actor
    Networks --> Critic
    Networks --> QNetwork
    
    Memory --> Buffer
    Memory --> PER
    Memory --> HER
    
    Agent --> Training
```

Sources: [readme.md:321-342](), [readme.md:407-421]()

### Neural Network Architectures

Neural networks are central to modern reinforcement learning implementations:

1. **Policy Networks**: Output action probabilities in stochastic policies or action values in deterministic policies
2. **Value Networks**: Approximate state values V(s) or action values Q(s,a)
3. **Dueling Architecture**: Separates state value and advantage estimation

Example from Dueling DQN implementation:
```python
def forward(self, x: t.Tensor) -> t.Tensor:
    feature1 = F.relu(self.feature_layer(x))
    feature2 = F.relu(self.feature_layer(x))
    # value
    value = self.value_layer(feature1)
    # advantage
    advantage = self.advantage_layer(feature2)
    # advantage satisfies sum(advantage)=0
    return value+advantage-advantage.mean(dim=1, keepdim=True)
```

Sources: [readme.md:487-500]()

### Experience Replay Mechanisms

Many algorithms use experience replay to improve sample efficiency:

1. **Standard Replay Buffer**: Stores transitions uniformly
2. **Prioritized Experience Replay (PER)**: Prioritizes transitions with high TD errors
3. **Hindsight Experience Replay (HER)**: Learns from failed trajectories by changing goals

Sources: [readme.md:407-421](), [readme.md:502-520]()

### Training Stabilization Techniques

To stabilize training, various techniques are employed:

1. **Target Networks**: Maintains separate networks for TD targets
2. **Double Q-Learning**: Reduces overestimation bias by decoupling action selection and evaluation
3. **Soft Updates**: Gradually updates target networks: θ_target ← τθ_target + (1-τ)θ
4. **Entropy Maximization**: Encourages exploration in policy-based methods

Sources: [readme.md:328-395]()

## Value Functions and Returns

Value functions estimate expected returns and guide decision-making:

```mermaid
flowchart TD
    subgraph "Value_Functions"
        State["State s"]
        Action["Action a"]
        StateValue["State-Value Function\nV(s)"]
        ActionValue["Action-Value Function\nQ(s,a)"]
        Advantage["Advantage Function\nA(s,a) = Q(s,a) - V(s)"]
    end
    
    State --> StateValue
    State --> ActionValue
    Action --> ActionValue
    ActionValue --> Advantage
    StateValue --> Advantage
    
    StateValue -->|"Estimates"| ExpectedReturn["Expected return\nfrom state s"]
    ActionValue -->|"Estimates"| ExpectedReturnAction["Expected return\nfrom state s, action a"]
    Advantage -->|"Measures"| ActionPreference["How much better\naction a is than average"]
```

The return (or cumulative future reward) is defined as:
- Undiscounted: U_t = R_t + R_{t+1} + R_{t+2} + ...
- Discounted: U_t = R_t + γR_{t+1} + γ²R_{t+2} + ...

The discount factor γ serves multiple purposes:
1. Accounts for uncertainty in future rewards
2. Prevents infinite returns in continuing tasks
3. Mathematically simplifies the learning process

Sources: [readme.md:77-86](), [readme.md:100-106]()

## On-Policy vs. Off-Policy Learning

The repository implements both on-policy and off-policy algorithms:

| Approach | Definition | Examples | Characteristics |
|----------|------------|----------|-----------------|
| **On-Policy** | Agent learns from actions it takes | SARSA, PPO, A2C | Stable but sample inefficient |
| **Off-Policy** | Agent learns from actions taken by another policy | Q-Learning, DQN, SAC | Sample efficient but potentially unstable |

Sources: [readme.md:107-108](), [readme.md:254-267]()

## Exploration vs. Exploitation

A key challenge in reinforcement learning is balancing exploration (trying new actions) and exploitation (choosing the best-known action):

- **ε-greedy**: With probability ε, choose random action; otherwise, choose best action
- **Boltzmann exploration**: Sample actions according to softmax distribution
- **Entropy regularization**: Add entropy bonus to encourage diverse policies
- **Noise addition**: Add noise to deterministic policies (e.g., in DDPG)

Sources: [readme.md:1215-1216]()

## Conclusion

This repository provides comprehensive implementations of reinforcement learning algorithms across different paradigms. Each implementation includes detailed documentation and is designed to be educational as well as practical.

For specific algorithm details, refer to the following pages:
- For value-based methods, see [Value-Based Methods](#2)
- For policy-based methods, see [Policy-Based Methods](#3)
- For actor-critic methods, see [Actor-Critic Methods](#4)
- For multi-agent methods, see [Multi-Agent Methods](#5)

---

