# Page: Overview and Key Concepts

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

# Page: Reinforcement Learning Fundamentals

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



This wiki page provides an overview of the fundamental concepts of reinforcement learning (RL) that form the foundation for all the algorithms implemented in this repository. It covers the core components of the RL framework, mathematical notations, and key concepts needed to understand the various algorithms like Q-learning, SARSA, DQN, Policy Gradient, and more. For information about the overall repository organization, see [Repository Organization](#1.2).

## Core RL Concepts

Reinforcement learning is a type of machine learning where an agent learns to make decisions by taking actions in an environment to maximize some notion of cumulative reward. It differs from supervised learning in that the agent learns from interaction with the environment rather than from labeled examples.

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Framework"
        Agent(["Agent"])
        Environment(["Environment"])
        Agent -- "Action (a)" --> Environment
        Environment -- "State (s), Reward (r)" --> Agent
    end
```

Sources: [readme.md:66-72]()

### Key Components

1. **Agent**: The decision-maker or learner
2. **Environment**: The world with which the agent interacts
3. **State (s)**: A specific situation or configuration of the environment
4. **Action (a)**: A choice made by the agent
5. **Reward (r)**: A signal from the environment indicating the goodness of an action
6. **Policy (π)**: The agent's strategy for selecting actions
7. **Value Function**: A prediction of future rewards

The agent's goal is to maximize the total cumulative reward it receives over time.

### Mathematical Notation

The repository uses consistent notation that's important to understand when reading the code:

| Symbol | Meaning |
|--------|---------|
| $s \in \mathcal{S}$ | State from the state space |
| $a \in \mathcal{A}$ | Action from the action space |
| $r \in \mathcal{R}$ | Reward |
| $S_t, A_t, R_t$ | Random variables for state, action, and reward at time t |
| $s_t, a_t, r_t$ | Observed values for state, action, and reward at time t |
| $U_t$ | Return (discounted cumulative future reward) |
| $\gamma$ | Discount factor |
| $P(s',r\|s,a)$ | Transition probability |
| $\pi(a\|s)$ | Stochastic policy |
| $\mu(s)$ | Deterministic policy |
| $V(s)$ | State value function |
| $Q(s,a)$ | Action value function |
| $A(s,a)$ | Advantage function |

Sources: [readme.md:43-65]()

## Markov Decision Processes (MDPs)

Almost all reinforcement learning problems can be formalized as Markov Decision Processes (MDPs). An MDP is a mathematical framework for modeling decision-making where outcomes are partly random and partly under the control of a decision-maker.

```mermaid
flowchart LR
    s1["State s1"] -- "a1 (reward r1)" --> s2["State s2"]
    s1 -- "a2 (reward r2)" --> s3["State s3"]
    s2 -- "a3 (reward r3)" --> s4["State s4"]
    s3 -- "a4 (reward r4)" --> s4
    s3 -- "a5 (reward r5)" --> s1
```

The key property of MDPs is the **Markov property**: the future depends only on the current state and not on the history of how the agent got there. This means that the current state contains all the information needed to determine the future.

Sources: [readme.md:69-70]()

## Policies

A policy defines the agent's behavior. It is a mapping from states to actions (or to a probability distribution over actions).

1. **Deterministic Policy**: $\pi(s) = a$ - For each state, a specific action is chosen
2. **Stochastic Policy**: $\pi(a|s) = P_\pi(A=a|S=s)$ - For each state, a probability distribution over actions is defined

The repository implements both types of policies depending on the algorithm:

```mermaid
flowchart LR
    subgraph "Policy Types"
        direction TB
        State["State s"] --> Policy["Policy π"]
        
        subgraph "Deterministic Policy"
            Policy --> Action["Specific Action a"]
        end
        
        subgraph "Stochastic Policy"
            Policy --> Dist["Probability Distribution\nover Actions"]
            Dist --> Sampling["Sampling\na ~ π(·|s)"]
            Sampling --> Action2["Action a"]
        end
    end
```

Sources: [readme.md:72-76]()

## Value Functions

Value functions are central to reinforcement learning. They estimate how good it is for an agent to be in a certain state or to take a certain action in a state.

### State-Value Function

The state-value function $V_\pi(s)$ represents the expected return when starting in state $s$ and following policy $\pi$ thereafter:

$$V_\pi(s) = \mathbb{E}_A[Q_\pi(s, A)] = \sum_a \pi(a|s)Q_\pi(s,a)$$

### Action-Value Function

The action-value function $Q_\pi(s,a)$ represents the expected return starting from state $s$, taking action $a$, and thereafter following policy $\pi$:

$$Q_\pi(s_t,a_t) = \mathbb{E}[U_t|S_t = s_t, A_t = a_t]$$

### Advantage Function

The advantage function $A_\pi(s,a)$ measures how much better taking action $a$ in state $s$ is compared to the average action in that state:

$$A_\pi(s,a) = Q_\pi(s,a) - V_\pi(s)$$

```mermaid
flowchart TD
    subgraph "Value Function Relationships"
        direction TB
        Q["Q(s,a): Action-Value Function\nHow good is action a in state s?"]
        V["V(s): State-Value Function\nHow good is state s?"]
        A["A(s,a): Advantage Function\nHow much better is action a\ncompared to average?"]
        
        Q -- "Expectation over actions" --> V
        Q -- "Subtract baseline V(s)" --> A
    end
```

Sources: [readme.md:77-98]()

## Return and Discounting

The **return** (or **cumulative future reward**) is what the agent aims to maximize. It's denoted as $U_t$ and is defined as:

$$U_t = R_t + R_{t+1} + R_{t+2} + ...$$

To handle infinite horizons and to model the preference for immediate rewards, we use **discounted return**:

$$U_t = \gamma^0 R_t + \gamma^1 R_{t+1} + \gamma^2 R_{t+2} + ...$$

where $\gamma \in [0,1]$ is the discount factor. Discounting serves several purposes:

1. Handling uncertainty of future rewards
2. Immediate rewards are often more valuable
3. Mathematical convenience (convergence)
4. Avoiding infinite returns in cyclic environments

The Bellman equation relates current and future values:

$$U_t = R_t + \gamma U_{t+1}$$

This recursive relationship is fundamental to many RL algorithms in the repository.

Sources: [readme.md:99-116]()

## Exploration vs. Exploitation

A fundamental challenge in reinforcement learning is the trade-off between exploration (trying new actions to discover their effects) and exploitation (choosing actions known to yield high rewards).

The randomness in RL comes from two sources:

1. **Action selection randomness**: When using stochastic policies, actions are sampled according to probabilities: $P[A=a|S=s] = \pi(a|s)$
2. **State transition randomness**: Taking action $a$ in state $s$ doesn't always lead to the same next state: $P[S'=s'|S=s,A=a] = p(s'|s,a)$

Different algorithms handle this trade-off in different ways:

| Algorithm | Exploration Strategy |
|-----------|----------------------|
| Q-learning | ε-greedy (random action with probability ε) |
| DQN | ε-greedy with decaying ε |
| DDPG | Adding noise to deterministic actions |
| SAC | Entropy maximization |

Sources: [readme.md:107-111]()

## Trajectories

A trajectory (or episode) is a sequence of states, actions, and rewards from the beginning to the end of an interaction:

$$(s_1, a_1, r_1, s_2, a_2, r_2, s_3, a_3, r_3, ..., s_n, a_n, r_n)$$

Many algorithms in the repository process entire trajectories to update their parameters, especially policy-based methods.

Sources: [readme.md:112-114]()

## Value-Based vs. Policy-Based Learning

There are two main approaches to reinforcement learning implemented in this repository:

```mermaid
flowchart TD
    subgraph "RL Approaches"
        direction TB
        RL["Reinforcement Learning"]
        VB["Value-Based Methods\nLearn Q*(s,a)"]
        PB["Policy-Based Methods\nLearn π(a|s)"]
        
        RL --> VB
        RL --> PB
        
        VB --> Q["Q-learning"]
        VB --> SARSA["SARSA"]
        VB --> DQN["DQN and variants"]
        
        PB --> PG["Policy Gradient"]
        PB --> AC["Actor-Critic Methods"]
        
        AC --> A2C["A2C"]
        AC --> DDPG["DDPG"]
        AC --> SAC["SAC"]
    end
```

### Value-Based Methods

Value-based methods learn the optimal value function $Q^*(s,a)$ and derive a policy from it. The agent selects actions that maximize the Q-value:

$$a_t = \arg\max_a Q^*(s_t, a)$$

Examples in the repository include:
- Q-learning
- SARSA
- Deep Q-Network (DQN) and its variants

### Policy-Based Methods

Policy-based methods directly learn the policy $\pi(a|s)$ without explicitly computing value functions. The agent samples actions from the policy:

$$a_t \sim \pi(\cdot|s_t)$$

Examples in the repository include:
- Policy Gradient (PG)
- Proximal Policy Optimization (PPO)
- Trust Region Policy Optimization (TRPO)

### Actor-Critic Methods

Actor-Critic methods combine the two approaches by learning both a policy (actor) and a value function (critic). The repository implements several actor-critic algorithms:
- Advantage Actor-Critic (A2C)
- Deep Deterministic Policy Gradient (DDPG)
- Soft Actor-Critic (SAC)

Sources: [readme.md:115-120](), [ProximalPolicyOptimization(PPO)/readme.md:36-42]()

## On-Policy vs. Off-Policy Learning

A key distinction between reinforcement learning algorithms is whether they are on-policy or off-policy.

```mermaid
flowchart TD
    subgraph "Learning Types"
        direction TB
        RL["Reinforcement Learning"]
        ON["On-Policy:\nAgent learns from its own actions"]
        OFF["Off-Policy:\nAgent learns from other policies' actions"]
        
        RL --> ON
        RL --> OFF
        
        ON --> SARSA["SARSA"]
        ON --> PG["Policy Gradient"]
        ON --> PPO["PPO"]
        
        OFF --> Q["Q-learning"]
        OFF --> DQN["DQN"]
        OFF --> DDPG["DDPG"]
        OFF --> SAC["SAC"]
    end
```

### On-Policy Learning

In on-policy learning, the agent learns the value of the policy being followed. The agent must follow the policy it is improving. Examples in the repository:
- SARSA
- Policy Gradient (PG)
- Proximal Policy Optimization (PPO)

### Off-Policy Learning

In off-policy learning, the agent learns from data generated by a different policy than the one being improved. This allows for experience replay and better exploration. Examples in the repository:
- Q-learning
- Deep Q-Network (DQN)
- Deep Deterministic Policy Gradient (DDPG)
- Soft Actor-Critic (SAC)

Sources: [readme.md:254-266](), [ProximalPolicyOptimization(PPO)/readme.md:36-42]()

## Temporal Difference Learning

Temporal Difference (TD) learning is a model-free method that combines ideas from Monte Carlo methods and dynamic programming. It updates estimates based on other learned estimates (bootstrapping).

TD learning is a core concept used in many algorithms in the repository, particularly for updating value functions:

1. Estimate value: $q = Q(s_t, a_t; \mathbf{w})$
2. Get next state and reward: $(s_{t+1}, r_t)$
3. Compute TD target: $y_t = r_t + \gamma \max_a Q(s_{t+1}, a; \mathbf{w})$
4. Compute TD error: $\delta_t = q - y_t$
5. Update parameters: $\mathbf{w} \leftarrow \mathbf{w} - \alpha \frac{\partial \mathcal{L}}{\partial \mathbf{w}}$, where $\mathcal{L} = \frac{1}{2}(q - y_t)^2$

This bootstrapping approach allows learning from incomplete episodes, which is more efficient than waiting for an episode to finish.

Sources: [readme.md:170-174](), [readme.md:188-199]()

## Experience Replay

Experience replay is a technique used in many off-policy algorithms where transitions are stored in a replay buffer and sampled randomly for training. This breaks correlations between consecutive experiences and improves sample efficiency.

Variations of experience replay implemented in the repository include:
- Standard Experience Replay (used in DQN, DDPG, SAC)
- Prioritized Experience Replay (PER) - samples transitions with higher TD errors more frequently
- Hindsight Experience Replay (HER) - learns from failed attempts by substituting achieved goals

```mermaid
flowchart TD
    subgraph "Experience Replay"
        direction TB
        Agent["Agent"] -- "Collect experience" --> Buffer["Replay Buffer\n(s, a, r, s')"]
        Buffer -- "Sample batch" --> Learning["Learning Update"]
        Learning -- "Update parameters" --> Agent
    end
```

Sources: [readme.md:326-332](), [readme.md:414-421]()

## Conclusion

These fundamental concepts form the basis for all reinforcement learning algorithms implemented in the repository. The next pages will delve into specific algorithm families, starting with [Value-Based Methods](#2).

---

# Page: Repository Organization

# Repository Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ProximalPolicyOptimization(PPO)/LunarLander.png](ProximalPolicyOptimization(PPO)/LunarLander.png)
- [ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png](ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml](ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py](ProximalPolicyOptimization(PPO)/PPOGitHub/train.py)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



This page explains how the Phoenix-Shen/ReinforcementLearning repository is structured and how to navigate between different algorithm implementations. It covers the file organization, main algorithm categories, shared patterns, and the relationships between implementations. For information about specific algorithms and their theoretical foundations, please see [Reinforcement Learning Fundamentals](#1.1).

## Repository Structure Overview

The repository is organized primarily by algorithm type, with each reinforcement learning algorithm having its own dedicated directory. This structure makes it easy to find specific implementations and understand the relationships between different algorithms.

```mermaid
flowchart TD
    Root["Repository Root"]
    
    Root --> Readme["readme.md: Main documentation"]
    Root --> Algorithm1["Algorithm Directories"]
    Root --> Config[".gitignore: Configuration files"]
    
    Algorithm1 --> QL["QLearning"]
    Algorithm1 --> SARSA["Sarsa"] 
    Algorithm1 --> SL["SarsaLambda"]
    Algorithm1 --> DQN["DeepQLearningNetwork(DQN)"]
    Algorithm1 --> DQNP["DQNwithPER"]
    Algorithm1 --> DuelingDQN["DuelingDQN"]
    Algorithm1 --> PG["PolicyGradient(PG)"]
    Algorithm1 --> AC["ActorCritic(AC)"]
    Algorithm1 --> PPO["ProximalPolicyOptimization(PPO)"]
    Algorithm1 --> DDPG["DDPG"]
    Algorithm1 --> TD3["TD3"]
    Algorithm1 --> TRPO["TRPO"]
    Algorithm1 --> MADDPG["MADDPG"]
    Algorithm1 --> Other["Other algorithms..."]
```

Sources: [readme.md:1-184](), [.gitignore:1-12]()

## Algorithm Classification

The algorithms in the repository are organized according to their fundamental approach to reinforcement learning. Each category has its own characteristics and implementation patterns.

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
    
    VB --> Q["Q-Learning (tabular)"]
    VB --> S["SARSA (tabular)"]
    VB --> DQN["Deep Q-Network"]
    DQN --> DDQN["Double DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    DQN --> DQN_PER["DQN with PER"]
    
    PB --> PG["Policy Gradient"]
    PB --> TRPO["Trust Region Policy Optimization"]
    PB --> PPO["Proximal Policy Optimization"]
    PPO --> DPPO["Distributed PPO"]
    
    AC --> ACA["Actor-Critic"]
    AC --> A2C["Advantage Actor-Critic"]
    AC --> ACER["Actor-Critic with Experience Replay"]
    AC --> DDPG["Deep Deterministic Policy Gradient"]
    AC --> TD3["Twin Delayed DDPG"]
    AC --> SAC["Soft Actor-Critic"]
    
    Multi --> MADDPG["Multi-Agent DDPG"]
```

Sources: [readme.md:17-40](), [readme.md:522-569]()

## Directory Structure Pattern

Most algorithm implementations follow a similar pattern of file organization, with some variations depending on the algorithm's complexity.

```mermaid
flowchart TD
    subgraph "Typical Algorithm Directory"
        dir["AlgorithmName/"]
        dir --> readme["readme.md: Algorithm explanation"]
        dir --> models["models.py: Neural network definitions"]
        dir --> agent["agent.py: Agent implementation"]
        dir --> buffer["buffer.py: Experience storage"]
        dir --> train["train.py: Training procedure"]
        dir --> utils["utils.py: Utility functions"]
        dir --> config["config.yaml: Hyperparameters"]
        dir --> results["Results directory (tensorboard logs, etc)"]
    end
```

For more complex algorithms with multiple implementations, subdirectories may be used to organize different versions:

```mermaid
flowchart TD
    PPO["ProximalPolicyOptimization(PPO)/"]
    PPO --> readme["readme.md: PPO explanation"]
    PPO --> PPOGitHub["PPOGitHub/: Implementation from GitHub"]
    PPO --> PPOMedium["PPOMedium/: Implementation from Medium"]
    PPO --> results["LunarLander.png, etc: Result visualizations"]
    
    PPOGitHub --> gh_config["config.yaml: Hyperparameters"]
    PPOGitHub --> gh_model["model.py: PPO implementation"]
    PPOGitHub --> gh_env["environment.py: Environment setup"]
    PPOGitHub --> gh_train["train.py: Training script"]
```

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml:1-27](), [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16](), [ProximalPolicyOptimization(PPO)/readme.md:1-69]()

## Implementation Components

Despite the diversity of algorithms, many implementations share common architectural components. The names and organization of these components help create consistency across the repository.

```mermaid
flowchart TD
    subgraph "Common Components"
        Agent["Agent: Interacts with environment"]
        Env["Environment: RL problem space"]
        Networks["Neural Networks: Approximate functions"]
        Memory["Experience Storage: Collect transitions"]
        Train["Training Loop: Update parameters"]
    end
    
    subgraph "Neural Networks"
        Policy["Policy Network: π(a|s)"]
        Value["Value Network: V(s)"]
        ActorNet["Actor Network: μ(s)"]
        CriticNet["Critic Network: Q(s,a)"]
        QNet["Q-Network: Q(s,a)"]
    end
    
    subgraph "Experience Storage"
        Buffer["Replay Buffer: Store transitions"]
        PER["Prioritized Experience Replay: Weight by TD error"]
        HER["Hindsight Experience Replay: Relabel goals"]
    end
    
    Agent --> Networks
    Agent --> Memory
    Agent <--> Env
    Agent --> Train
    
    Networks --> Policy
    Networks --> Value
    Networks --> ActorNet
    Networks --> CriticNet
    Networks --> QNet
    
    Memory --> Buffer
    Memory --> PER
    Memory --> HER
```

Sources: [readme.md:177-199](), [readme.md:319-421]()

## Algorithm Relationships and Evolution

The repository represents an evolutionary development of reinforcement learning techniques, with algorithms building upon and improving each other. Understanding these relationships helps navigate the codebase efficiently.

```mermaid
flowchart LR
    %% Value-based methods evolution
    Q["Q-Learning"] --> S["SARSA"]
    S --> SL["SarsaLambda"]
    Q --> DQN["Deep Q-Network"]
    DQN --> DDQN["Double DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    DQN --> DQN_PER["DQN with PER"]
    
    %% Policy-based methods evolution
    PG["Policy Gradient"] --> TRPO["TRPO"]
    TRPO --> PPO["PPO"]
    PPO --> DPPO["DPPO"]
    
    %% Actor-Critic methods evolution
    PG --> AC["Actor-Critic"]
    Q --> AC
    AC --> A2C["A2C"]
    AC --> A3C["A3C"]
    AC --> DDPG["DDPG"]
    DDPG --> TD3["TD3"]
    DDPG --> SAC["SAC"]
    DDPG --> MADDPG["MADDPG"]
    
    %% Experience Replay connections
    ER["Experience Replay"] -.-> DQN
    ER -.-> DDPG
    ER -.-> TD3
    ER -.-> SAC
    PER["Prioritized ER"] -.-> DQN_PER
    PER -.-> SAC_PER["SAC with PER"]
```

Sources: [readme.md:177-421](), [readme.md:43-116]()

## Multiple Implementation Variants

Some algorithms in the repository have multiple implementations, each with its own approach or source. For example, PPO has implementations from different sources:

```mermaid
flowchart TD
    PPO["ProximalPolicyOptimization (PPO)"]
    PPO --> Readme["readme.md: 
    Explains both implementations"]
    
    PPO --> Medium["PPOMedium/: 
    Implementation from Medium blog post"]
    PPO --> GitHub["PPOGitHub/: 
    Implementation from GitHub repository"]
    
    Medium --> Medium_Files["Python files implementing PPO"]
    GitHub --> Config["config.yaml: Configuration parameters"]
    GitHub --> Model["model.py: PPO implementation"]
    GitHub --> Env["environment.py: Environment wrapper"]
    GitHub --> Train["train.py: Training script"]
    
    PPO --> Results["Result visualizations:
    LunarLander.png, etc."]
```

Sources: [ProximalPolicyOptimization(PPO)/readme.md:1-10](), [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml:1-27](), [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16]()

## File Naming and Organization Conventions

The repository follows certain conventions for file naming and organization:

1. **Algorithm Directories**: Named after the algorithm, sometimes with parentheses (e.g., `PolicyGradient(PG)`)
2. **Main Documentation**: Each algorithm has a `readme.md` file explaining its theory and implementation
3. **Implementation Files**: Typically include:
   - `models.py`: Neural network architecture definitions
   - `agent.py`: Agent class that interacts with the environment
   - `buffer.py` or similar: Experience storage mechanisms
   - `train.py`: Training script to run the algorithm
4. **Configuration**: Some implementations use `config.yaml` for hyperparameters
5. **Results**: Often stored as images (`.png`) showing training curves

Sources: [ProximalPolicyOptimization(PPO)/readme.md:1-69](), [.gitignore:1-12]()

## Navigation Tips

To effectively navigate the repository:

1. **Start with the main readme**: The repository's `readme.md` file provides a comprehensive overview of all implemented algorithms and key concepts
2. **Find your algorithm category**: Determine if the algorithm is value-based, policy-based, actor-critic, or multi-agent
3. **Locate the algorithm directory**: Look for the directory named after your algorithm of interest
4. **Read the algorithm-specific readme**: Each algorithm directory contains a detailed explanation of the specific implementation
5. **Examine core files**: Look at model definitions, agent implementations, and training scripts
6. **Check for variants**: Some algorithms have multiple implementations in subdirectories

Ignored Files (from `.gitignore`):
- Editor configuration files (`.vscode`)
- Python cache files (`__pycache__`)
- Model checkpoints (`.pth`, `.pkl`)
- TensorBoard event files
- Results directories

Sources: [readme.md:1-40](), [.gitignore:1-12]()

## Contribution and Extension

When contributing to the repository or extending it with new algorithms, follow these patterns:

1. Create a new directory for your algorithm following the naming convention
2. Include a comprehensive `readme.md` explaining the algorithm
3. Implement the core components (models, agent, training loop)
4. Use the shared experience replay mechanisms if appropriate
5. Add the algorithm to the progress table in the main README

Sources: [readme.md:17-40]()

---

# Page: Value-Based Methods

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Value-based methods are a fundamental family of reinforcement learning (RL) algorithms that focus on estimating the expected return (cumulative future rewards) from being in a particular state or taking a specific action in a state. These methods learn a value function, from which a policy can be derived. This page documents the implementation of various value-based methods in the reinforcement learning repository, focusing on their theory, implementation details, and architectural components.

For information about policy-based methods, see [Policy-Based Methods](#3). For actor-critic methods that combine both value-based and policy-based approaches, see [Actor-Critic Methods](#4).

## Core Concepts

Value-based methods estimate how good it is for an agent to be in a given state (state-value function) or how good it is to perform a specific action in a given state (action-value function).

### State-Value vs. Action-Value Functions

Value functions are central to value-based methods:

| Function | Symbol | Definition | Purpose |
|----------|--------|------------|---------|
| State-Value Function | V(s) | Expected return from state s | Evaluates the overall "goodness" of states |
| Action-Value Function | Q(s,a) | Expected return from taking action a in state s | Determines the relative value of different actions |
| Advantage Function | A(s,a) | Q(s,a) - V(s) | Measures how much better an action is compared to the average action |

### Bellman Equation

The Bellman equation forms the mathematical foundation of value-based methods:

For Q-values: Q(s,a) = r + γ * max<sub>a'</sub> Q(s',a')

Where:
- r is the immediate reward
- γ is the discount factor
- s' is the next state
- a' is the next action

Sources: [readme.md:176-200]()

### TD Learning

Temporal Difference (TD) learning is a key concept in value-based methods that combines ideas from Monte Carlo methods and dynamic programming. TD learning updates value estimates based on other value estimates without waiting for the final outcome.

```mermaid
flowchart LR
    subgraph "TD Learning Process"
        direction LR
        S["State (s)"] --> A["Action (a)"]
        A --> R["Reward (r)"]
        R --> S_["Next State (s')"]
        S_ --> TD["Calculate TD Target: r + γ·max Q(s',a')"]
        TD --> ERR["Calculate TD Error: Q(s,a) - TD Target"]
        ERR --> UP["Update Q-value"]
    end
```

Sources: [readme.md:188-199]()

## Key Value-Based Algorithms

### Q-Learning

Q-Learning is an off-policy TD control algorithm that learns the optimal action-value function independently of the agent's current policy.

#### Algorithm Steps

1. Observe state s<sub>t</sub>
2. Choose action a<sub>t</sub> using ε-greedy policy
3. Execute a<sub>t</sub>, observe reward r<sub>t</sub> and next state s<sub>t+1</sub>
4. Calculate TD target: y<sub>t</sub> = r<sub>t</sub> + γ · max<sub>a</sub> Q*(s<sub>t+1</sub>, a)
5. Update Q-values: Q*(s<sub>t</sub>, a<sub>t</sub>) ← Q*(s<sub>t</sub>, a<sub>t</sub>) - α · (Q*(s<sub>t</sub>, a<sub>t</sub>) - y<sub>t</sub>)
6. Repeat

Sources: [readme.md:244-253]()

### SARSA

SARSA (State-Action-Reward-State-Action) is an on-policy TD control algorithm that learns the action-value function for the policy being followed.

#### Differences from Q-Learning

- Q-Learning is off-policy (learns about the optimal policy while following an exploratory policy)
- SARSA is on-policy (learns about the policy it's currently following)
- Q-Learning uses max<sub>a</sub> Q(s<sub>t+1</sub>, a) in its update rule
- SARSA uses Q(s<sub>t+1</sub>, a<sub>t+1</sub>) where a<sub>t+1</sub> is the action actually taken

#### Algorithm Steps

1. Observe state s<sub>t</sub> and choose action a<sub>t</sub>
2. Execute a<sub>t</sub>, observe reward r<sub>t</sub> and next state s<sub>t+1</sub>
3. Choose next action a<sub>t+1</sub> according to policy
4. Calculate TD target: y<sub>t</sub> = r<sub>t</sub> + γ · Q(s<sub>t+1</sub>, a<sub>t+1</sub>)
5. Update Q-values: Q(s<sub>t</sub>, a<sub>t</sub>) ← Q(s<sub>t</sub>, a<sub>t</sub>) - α · (Q(s<sub>t</sub>, a<sub>t</sub>) - y<sub>t</sub>)
6. Repeat

Sources: [readme.md:254-297]()

### Evolution of Value-Based Methods

```mermaid
flowchart TD
    subgraph "Value-Based Methods Evolution"
        direction LR
        Q["Q-Learning"] --> S["SARSA"]
        S --> DQN["Deep Q-Network"]
        DQN --> DDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling DQN"]
        DQN --> PER["DQN with PER"]
    end

    subgraph "Key Improvements"
        direction TB
        NN["Neural Networks"] -.-> DQN
        ER["Experience Replay"] -.-> DQN
        FQT["Fixed Q-targets"] -.-> DQN
        OE["Overestimation Fix"] -.-> DDQN
        AD["Advantage Decomposition"] -.-> DuelingDQN
        PS["Priority Sampling"] -.-> PER
    end
```

Sources: [readme.md:176-199](), [readme.md:320-333]()

## Deep Q-Network (DQN)

DQN extends Q-learning by using a neural network to approximate the Q-function, addressing the limitations of tabular methods in environments with large state spaces.

### Key Features

1. **Neural Network Approximation** - Uses neural networks to estimate Q-values instead of storing them in a table
2. **Experience Replay** - Stores experiences in a replay buffer and samples randomly to break correlations between consecutive samples
3. **Fixed Q-targets** - Uses a separate target network to generate TD targets, stabilizing training

### DQN Architecture and Process

```mermaid
flowchart TB
    subgraph "DQN Components"
        direction TB
        State["State Input"] --> NN["Q-Network: Q(s,a;θ)"]
        NN --> QValues["Q-Values for All Actions"]
        Action["Action Selection (ε-greedy)"] --> Env["Environment"]
        QValues --> Action
        Env --> R["Reward"]
        Env --> NextState["Next State"]
        
        State & Action & R & NextState --> Memory["Experience Replay Buffer"]
        Memory --> |"Sample Batch"| Training
        
        TargetNN["Target Q-Network: Q(s,a;θ⁻)"] --> |"Calculate TD Targets"| Training["Training Update"]
        Training --> |"Update Weights"| NN
        Training --> |"Periodic Copy"| TargetNN
    end
```

Sources: [readme.md:318-337](), [readme.md:391-413]()

### Double DQN

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection and evaluation.

#### The Overestimation Problem

DQN tends to overestimate Q-values due to the max operation in the TD target. This is particularly problematic when the estimates have noise.

#### Solution

Double DQN uses the main network to select the best action and the target network to evaluate it:

1. a* = argmax<sub>a</sub> Q(s<sub>t+1</sub>, a; θ)
2. y<sub>t</sub> = r<sub>t</sub> + γ · Q(s<sub>t+1</sub>, a*; θ<sup>-</sup>)

This reduces overestimation because the errors in the two networks are not perfectly correlated.

Sources: [readme.md:332-350](), [readme.md:376-398]()

### Dueling DQN

Dueling DQN decomposes the Q-function into two components: a state-value function and an advantage function.

#### Architecture

```mermaid
flowchart LR
    subgraph "Dueling DQN Network Architecture"
        direction LR
        Input["State Input"] --> Feature["Feature Layer"]
        Feature --> Value["Value Stream: V(s)"]
        Feature --> Advantage["Advantage Stream: A(s,a)"]
        Value & Advantage --> Combine["Q(s,a) = V(s) + A(s,a) - mean(A(s))"]
        Combine --> Output["Q-Values"]
    end
```

#### Mathematical Formulation

Q(s,a) = V(s) + A(s,a) - mean(A(s,·))

Where:
- V(s) estimates the value of being in state s
- A(s,a) estimates the advantage of taking action a in state s
- Subtracting the mean advantage helps with identifiability

Sources: [readme.md:430-476](), [DuelingDQN/models.py:123-144]()

### Prioritized Experience Replay (PER)

PER improves experience replay by prioritizing transitions with high TD-errors, focusing learning on more informative experiences.

#### Key Components

1. **Priority Assignment** - Transitions with higher TD-errors are given higher priority
2. **SumTree Data Structure** - Efficient storage and sampling of prioritized experiences
3. **Importance Sampling** - Corrects the bias introduced by non-uniform sampling

```mermaid
flowchart TD
    subgraph "Prioritized Experience Replay System"
        direction TB
        Exp["Experience (s,a,r,s')"] --> TDE["TD Error Calculation"]
        TDE --> Priority["Priority Assignment"]
        Priority --> SumTree["SumTree Data Structure"]
        SumTree --> Sampling["Priority-Based Sampling"]
        Sampling --> Update["Network Update"]
        Update --> |"New TD Errors"| Priority
    end

    subgraph "SumTree Implementation"
        direction TB
        Root["Root Node (Total Priority)"] --> Left["Left Subtree"]
        Root --> Right["Right Subtree"]
        Left --> LL["Left Leaves"]
        Left --> LR["Right Leaves"]
        Right --> RL["Left Leaves"]
        Right --> RR["Right Leaves"]
        LL & LR & RL & RR --> |"Store"| Data["Experience Data Array"]
    end
```

#### Implementation

The repository implements PER using a SumTree data structure, which allows efficient storage and retrieval of experiences based on their priorities. The SumTree class maintains a binary tree where leaf nodes contain the priorities and a separate array stores the actual experience data.

Key operations:
- `add` - Adds a new experience with a given priority
- `update` - Updates the priority of an existing experience
- `get_leaf` - Samples experiences based on their priorities
- `batch_update` - Updates priorities for a batch of experiences after learning

Sources: [DuelingDQN/models.py:12-116](), [readme.md:502-520]()

## Implementation Details

### DuelingDQN with PER

The repository implements a complete DuelingDQN with Prioritized Experience Replay. The main components are:

1. `SumTree` - Data structure for efficient priority-based sampling
2. `MEMORY_BUFFER_PER` - Memory buffer that uses SumTree for prioritized experience replay
3. `_DQN` - Neural network with separate value and advantage streams
4. `DuelingDQN` - Main class that brings everything together

#### Network Architecture

The Dueling DQN architecture splits the network into two streams after a common feature layer:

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

Sources: [DuelingDQN/models.py:135-144]()

#### Training Process

The training process follows these steps:

1. Choose actions using ε-greedy policy
2. Store transitions (s,a,r,s') in the prioritized replay buffer
3. Sample a batch of transitions based on their priorities
4. Calculate TD-targets using the target network
5. Update the main network using the sampled batch
6. Periodically update the target network
7. Update priorities in the replay buffer based on new TD-errors

Sources: [DuelingDQN/models.py:178-226]()

## Comparison of Value-Based Methods

| Method | Key Feature | Advantage | Limitation |
|--------|-------------|-----------|------------|
| Q-Learning | Off-policy TD learning | Simple, works with discrete action spaces | Tabular method, limited to small state spaces |
| SARSA | On-policy TD learning | More conservative, better in risky environments | Tabular method, limited to small state spaces |
| DQN | Neural network approximation | Handles large state spaces | Overestimation bias, training instability |
| Double DQN | Decoupled action selection/evaluation | Reduces overestimation | Slightly more complex implementation |
| Dueling DQN | Value/Advantage decomposition | Better policy evaluation | More parameters to learn |
| DQN with PER | Priority-based sampling | More efficient learning | Implementation complexity, additional hyperparameters |

Sources: [readme.md:320-520]()

## When to Use Value-Based Methods

Value-based methods are most suitable when:

1. The environment has a discrete action space
2. The optimal policy is deterministic
3. The goal is to find the optimal action for each state

For continuous action spaces or when stochastic policies are needed, consider using [Policy-Based Methods](#3) or [Actor-Critic Methods](#4) instead.

Sources: [readme.md:522-570]()

---

# Page: Q-Learning and SARSA

# Q-Learning and SARSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [QLearningReconstruction/Maze_env.py](QLearningReconstruction/Maze_env.py)
- [QLearningReconstruction/QLearningAlgorithmUpdate.py](QLearningReconstruction/QLearningAlgorithmUpdate.py)
- [QLearningReconstruction/RL_brain.py](QLearningReconstruction/RL_brain.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document explains two foundational value-based reinforcement learning algorithms: Q-Learning and SARSA (State-Action-Reward-State-Action). Both are tabular methods that maintain a table of Q-values to represent the expected future rewards for taking specific actions in specific states. While these algorithms share similarities, they differ fundamentally in their update mechanisms and policy evaluation approaches. This page covers the theoretical background, implementation details, and comparisons between these algorithms as implemented in the repository.

For more advanced value-based methods that extend these concepts to deep neural networks, see [Deep Q-Networks (DQN)](#2.2).

## Reinforcement Learning Fundamentals

In reinforcement learning, an agent interacts with an environment by taking actions and receiving rewards. The goal is to learn a policy (a mapping from states to actions) that maximizes cumulative future rewards.

Key concepts relevant to Q-Learning and SARSA:

- **State (s)**: The current situation the agent observes
- **Action (a)**: What the agent can do in a given state
- **Reward (r)**: Immediate feedback from the environment after taking an action
- **Q-value Q(s,a)**: Expected cumulative future reward for taking action a in state s
- **Policy (π)**: A strategy for selecting actions in states

Sources: [readme.md:43-87]()

## Comparison of Q-Learning and SARSA

```mermaid
flowchart TB
    subgraph "Common Components"
        direction TB
        s["Current State (s)"]
        a["Action (a)"]
        r["Reward (r)"]
        s_next["Next State (s')"]
    end

    subgraph "Q-Learning (Off-Policy)"
        direction TB
        qlearn_td["TD Target = r + γ * max_a Q(s', a)"]
        qlearn_update["Q(s, a) ← Q(s, a) + α * (TD Target - Q(s, a))"]
    end

    subgraph "SARSA (On-Policy)"
        direction TB
        a_next["Next Action (a')"]
        sarsa_td["TD Target = r + γ * Q(s', a')"]
        sarsa_update["Q(s, a) ← Q(s, a) + α * (TD Target - Q(s, a))"]
    end

    s --> a
    a --> r
    r --> s_next
    
    s --> qlearn_td
    r --> qlearn_td
    s_next --> qlearn_td
    qlearn_td --> qlearn_update
    
    s --> sarsa_td
    r --> sarsa_td
    s_next --> a_next
    a_next --> sarsa_td
    sarsa_td --> sarsa_update
```

Title: Q-Learning and SARSA Algorithm Comparison

| Feature | Q-Learning | SARSA |
|---------|------------|-------|
| Full name | Quality Learning | State-Action-Reward-State-Action |
| Policy type | Off-policy | On-policy |
| TD target | r + γ * max Q(s', a) | r + γ * Q(s', a') |
| Update sequence | Select action → Execute action → Update Q-table | Execute action → Select next action → Update Q-table |
| Exploration vs Exploitation | Can learn optimal policy while following exploratory policy | Must balance exploration and exploitation |
| Convergence | Can be more aggressive in learning | Generally more conservative |

Sources: [readme.md:200-266]()

## Algorithmic Details

### Q-Learning

Q-Learning is an off-policy temporal-difference control algorithm. "Off-policy" means it learns about the optimal policy regardless of which policy is being followed.

The Q-Learning update rule is:

```
Q(s, a) ← Q(s, a) + α * [r + γ * max_a' Q(s', a') - Q(s, a)]
```

Where:
- α is the learning rate
- γ is the discount factor for future rewards
- max_a' Q(s', a') is the maximum Q-value possible in the next state

```mermaid
flowchart TD
    Begin(["Start"]) -->  Reset["Reset environment"]
    Reset --> Observe["Observe state s"]
    Observe --> Choose["Choose action a using ε-greedy policy"]
    Choose --> Take["Take action a, observe reward r and next state s'"]
    Take --> Update["Update Q(s,a) = Q(s,a) + α * (r + γ * max_a' Q(s',a') - Q(s,a))"]
    Update --> Terminal{"Is s' terminal?"}
    Terminal -->|"No"| Set["s ← s'"]
    Set --> Choose
    Terminal -->|"Yes"| Episode{"End of episodes?"}
    Episode -->|"No"| Reset
    Episode -->|"Yes"| End(["End"])
```

Title: Q-Learning Algorithm Flowchart

Sources: [readme.md:200-245](), [QLearningReconstruction/RL_brain.py:31-40]()

### SARSA

SARSA is an on-policy temporal-difference control algorithm. "On-policy" means it learns the value of the policy being followed, including the exploration steps.

The SARSA update rule is:

```
Q(s, a) ← Q(s, a) + α * [r + γ * Q(s', a') - Q(s, a)]
```

Where:
- a' is the action selected in state s' by the same policy that selected action a in state s

```mermaid
flowchart TD
    Begin(["Start"]) -->  Reset["Reset environment"]
    Reset --> Observe["Observe state s"]
    Observe --> Choose["Choose action a using ε-greedy policy"]
    Choose --> Take["Take action a, observe reward r and next state s'"]
    Take --> ChooseNext["Choose next action a' using ε-greedy policy"]
    ChooseNext --> Update["Update Q(s,a) = Q(s,a) + α * (r + γ * Q(s',a') - Q(s,a))"]
    Update --> Terminal{"Is s' terminal?"}
    Terminal -->|"No"| Set["s ← s', a ← a'"]
    Set --> Take
    Terminal -->|"Yes"| Episode{"End of episodes?"}
    Episode -->|"No"| Reset
    Episode -->|"Yes"| End(["End"])
```

Title: SARSA Algorithm Flowchart

Sources: [readme.md:254-297]()

## Implementation Details

### Q-Learning Implementation

The repository implements Q-Learning using a tabular approach with a pandas DataFrame to store the Q-values. The implementation can be found in the `QLearningTable` class in `RL_brain.py`.

```mermaid
classDiagram
    class QLearningTable {
        +actions: list
        +lr: float
        +gamma: float
        +epsilon: float
        +q_table: DataFrame
        +choose_action(observation)
        +learn(s, a, r, s_)
        +check_state_exist(state)
    }
```

Title: Q-Learning Class Structure

Key components of the implementation:

1. **Initialization**: Sets up parameters (learning rate, discount factor, exploration rate) and creates an empty Q-table.
   ```python
   self.q_table = pd.DataFrame(columns=self.actions, dtype=np.float64)
   ```

2. **Action Selection (ε-greedy)**: With probability ε, selects the action with the highest Q-value; otherwise, selects a random action.
   ```python
   if np.random.uniform() < self.epsilon:
       # Select best action
       action = np.random.choice(state_action[state_action == np.max(state_action)].index)
   else:
       # Select random action
       action = np.random.choice(self.actions)
   ```

3. **Learning**: Updates the Q-value based on the reward and the maximum Q-value in the next state.
   ```python
   q_predict = self.q_table.loc[s, a]
   if s_ != 'terminal':
       q_target = r + self.gamma * self.q_table.loc[s_, :].max()
   else:
       q_target = r
   self.q_table.loc[s, a] += self.lr * (q_target - q_predict)
   ```

Sources: [QLearningReconstruction/RL_brain.py:5-51]()

### Environment Interaction

The Q-Learning algorithm interacts with a maze environment defined in `Maze_env.py`. The main interaction loop is implemented in `QLearningAlgorithmUpdate.py`.

```mermaid
sequenceDiagram
    participant Agent as "QLearningTable"
    participant Env as "Maze Environment"
    
    loop for each episode
        Env->>Env: Reset environment
        Env->>Agent: Provide initial state s
        
        loop until terminal state
            Agent->>Agent: choose_action(s)
            Agent->>Env: Execute action a
            Env->>Env: Update state
            Env->>Agent: Return (s', r, done)
            Agent->>Agent: learn(s, a, r, s')
            Agent->>Agent: s = s'
            
            alt is terminal state
                break
            end
        end
    end
```

Title: Agent-Environment Interaction Flow

The main update loop follows these steps:
1. Initialize/reset the environment
2. Observe the current state
3. Choose an action using the ε-greedy policy
4. Execute the action and observe the next state and reward
5. Update the Q-table
6. Move to the next state
7. Repeat until reaching a terminal state or maximum steps

Sources: [QLearningReconstruction/QLearningAlgorithmUpdate.py:5-34](), [QLearningReconstruction/Maze_env.py:26-130]()

## Key Differences and Considerations

### Off-Policy vs On-Policy

The fundamental difference between Q-Learning and SARSA lies in their policy evaluation approach:

1. **Q-Learning (Off-Policy)**:
   - Uses the maximum Q-value of the next state regardless of which action is actually taken
   - Can learn the optimal policy while following an exploratory policy
   - More aggressive in learning, which can lead to optimal policies faster but with more variance

2. **SARSA (On-Policy)**:
   - Uses the Q-value of the action that is actually selected in the next state
   - The policy being evaluated is the same as the policy being followed
   - More conservative, takes into account the exploration policy

```mermaid
flowchart LR
    subgraph "Q-Learning"
        ql_current["Q(s, a)"] --> ql_td["TD Target"]
        ql_td --> ql_update["Q(s, a) Update"]
        ql_max["max Q(s', a')"] --> ql_td
    end
    
    subgraph "SARSA"
        sarsa_current["Q(s, a)"] --> sarsa_td["TD Target"]
        sarsa_td --> sarsa_update["Q(s, a) Update"]
        sarsa_next["Q(s', a')"] --> sarsa_td
    end
    
    ql_choose["Choose action a' using policy"] -.-> sarsa_next
    
    note["Note: In SARSA, the action a' is chosen\nusing the same policy as used for action a.\nIn Q-Learning, the maximum Q-value in s'\nis used regardless of policy."]
```

Title: Q-Learning vs SARSA Update Mechanism

Sources: [readme.md:254-266]()

### Practical Considerations

When deciding between Q-Learning and SARSA:

- **Safety**: SARSA is more conservative and may be better in environments where exploration has significant risks, as it considers the exploration policy in its updates.
  
- **Optimality**: Q-Learning directly approximates the optimal action-value function Q*, potentially reaching optimal policies faster in safe environments.

- **Convergence**: SARSA is generally more stable in stochastic environments as it accounts for the actual behavior of the agent.

- **Exploration-Exploitation Balance**: Q-Learning can maintain a higher exploration rate while still learning an optimal policy, while SARSA must balance exploration with the quality of the learned policy.

Sources: [readme.md:254-297]()

## Implementation Example

The repository provides a complete implementation of Q-Learning applied to a grid-world maze environment. Here's how the pieces fit together:

```mermaid
flowchart TB
    subgraph "Architecture Components"
        direction TB
        env["Maze Environment\n(Maze_env.py)"]
        agent["Q-Learning Agent\n(RL_brain.py)"]
        main["Main Loop\n(QLearningAlgorithmUpdate.py)"]
    end
    
    main -->|"Creates"| env
    main -->|"Creates"| agent
    main -->|"Controls interaction"| interaction
    
    subgraph "Interaction Flow"
        direction TB
        interaction["Agent-Environment\nInteraction"]
        observe["Observe State"]
        choose["Choose Action"]
        act["Take Action"]
        learn["Update Q-Table"]
    end
    
    interaction --> observe
    observe --> choose
    choose --> act
    act --> learn
    learn -->|"Next timestep"| observe
    
    env -->|"Provides states\nand rewards"| observe
    env -->|"Receives actions"| act
    agent -->|"Implements"| choose
    agent -->|"Implements"| learn
```

Title: Q-Learning Implementation Architecture

While the repository doesn't contain a separate SARSA implementation, it could be easily implemented by modifying the `learn` method in the `QLearningTable` class to use the Q-value of the next selected action instead of the maximum Q-value.

Sources: [QLearningReconstruction/QLearningAlgorithmUpdate.py:5-43](), [QLearningReconstruction/RL_brain.py:5-51](), [QLearningReconstruction/Maze_env.py:26-147]()

---

# Page: Deep Q-Networks (DQN)

# Deep Q-Networks (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Deep Q-Networks (DQN) is a value-based reinforcement learning algorithm that combines Q-learning with deep neural networks to approximate the action-value function. This page documents the DQN implementation in the reinforcement learning repository, including its key features and extensions. For basic Q-learning and SARSA, see [Q-Learning and SARSA](#2.1). For variants like Dueling DQN, see [Dueling DQN](#2.3), and for Prioritized Experience Replay, see [Prioritized Experience Replay](#2.4).

## Overview

DQN overcomes limitations of traditional Q-learning by using neural networks as function approximators to handle high-dimensional state spaces. The implementation includes key innovations that stabilize training:

1. Experience replay - storing and reusing past experiences
2. Fixed Q-targets - using a separate target network to reduce moving target problems
3. Extensions like Double DQN to address overestimation bias

```mermaid
graph TD
    subgraph "DQN Architecture"
        S["State"] --> NN["Neural Network Q(s,a;θ)"]
        NN --> Q["Q-values for actions"]
        Q --> A["Select action (ε-greedy)"]
        A --> E["Environment"]
        E --> R["Reward + Next State"]
        R --> M["Experience Buffer"]
        M --> B["Sample Batch"]
        B --> L["Calculate Loss"]
        
        S --> TN["Target Network Q(s,a;θ-)"]
        TN --> TQ["Target Q-values"]
        TQ --> TD["TD Target"]
        TD --> L
        L --> U["Update Network θ"]
        U -.-> P["Periodically Copy Weights"]
        P -.-> TN
    end
```

Sources: [readme.md:319-423]()

## Key Components

### Neural Network Architecture

DQN uses a neural network to approximate the Q-function. The network takes a state as input and outputs Q-values for each possible action. In the codebase, this is implemented as the `_DQN` class in the Dueling DQN implementation:

```mermaid
graph LR
    subgraph "Basic DQN Network Structure"
        I["Input Layer (State)"] --> H["Hidden Layers"]
        H --> O["Output Layer (Q-values for each action)"]
    end
```

Sources: [DuelingDQN/models.py:123-144]()

### Experience Replay

Experience replay stores transitions (s, a, r, s') in a replay buffer and samples randomly during training. This breaks correlation between consecutive samples and improves learning stability.

```mermaid
sequenceDiagram
    participant A as Agent
    participant E as Environment
    participant B as Replay Buffer
    participant N as Neural Network
    
    A->>E: Take action at
    E->>A: Return (st, at, rt, st+1)
    A->>B: Store transition
    loop Every training step
        A->>B: Sample random batch
        B->>A: Return batch of transitions
        A->>N: Update network using batch
    end
```

In the implementation, the standard experience replay is enhanced with prioritization in the Dueling DQN implementation:

Sources: [readme.md:414-421]()

### Fixed Q-Targets

DQN uses a separate target network with parameters θ- that are periodically updated with the online network's parameters θ. This reduces the moving target problem inherent in TD learning.

```mermaid
graph TB
    subgraph "Fixed Q-Targets Mechanism"
        MN["Main Network θ"] --> TD["TD Target Calculation"]
        TN["Target Network θ-"] --> TD
        TD --> L["Loss Calculation"]
        MN --> L
        L --> U["Update Main Network"]
        U -.-> C["Copy weights every N steps"]
        C -.-> TN
    end
```

Sources: [readme.md:329-377]()

## Algorithm

The DQN algorithm works as follows:

1. Initialize main network with random weights θ
2. Initialize target network with weights θ- = θ
3. Initialize replay buffer
4. For each episode:
   - Observe initial state s
   - For each step:
     - Select action a using ε-greedy policy based on main network
     - Execute action a, observe reward r and next state s'
     - Store transition (s, a, r, s') in replay buffer
     - Sample random batch from replay buffer
     - Calculate TD target: y = r + γ * max_a' Q(s', a'; θ-)
     - Update network by minimizing loss: (Q(s, a; θ) - y)²
     - Every N steps, update target network: θ- = θ
     - s = s'

Sources: [readme.md:319-373]()

## TD Learning in DQN

DQN uses Temporal Difference (TD) learning to update the Q-network:

1. The network predicts Q(s, a; θ) as an estimate of expected return
2. We calculate a more accurate TD target: y = r + γ * max_a' Q(s', a'; θ-)
3. We update the network to minimize the difference between these values
4. This bootstrapping approach allows learning without waiting for complete episodes

```mermaid
graph LR
    subgraph "TD Learning Process"
        Q["Q(s,a;θ)"] --> L["Loss"]
        TD["r + γ * max Q(s',a';θ-)"] --> L
        L --> U["Update Network"]
    end
```

Sources: [readme.md:188-199](), [readme.md:400-412]()

## Double DQN

The standard DQN can overestimate Q-values due to the max operation in the TD target. Double DQN addresses this by decoupling action selection and evaluation:

1. Use the main network to select the action: a* = argmax_a Q(s', a; θ)
2. Use the target network to evaluate it: y = r + γ * Q(s', a*; θ-)

This simple modification reduces overestimation and improves performance.

```mermaid
graph TD
    subgraph "Double DQN Target Calculation"
        S["State s'"] --> MN["Main Network Q(s',a;θ)"]
        S --> TN["Target Network Q(s',a;θ-)"]
        MN --> AS["Action Selection: a* = argmax_a Q(s',a;θ)"]
        AS --> AE["Action Evaluation: Q(s',a*;θ-)"]
        TN --> AE
        AE --> TD["TD Target: r + γ * Q(s',a*;θ-)"]
    end
```

Sources: [readme.md:377-398]()

## Implementation Details

The DQN implementation in the codebase includes several classes:

### Network Structure

The DQN network architecture is defined in the `_DQN` class, which is part of the Dueling DQN implementation:

```mermaid
classDiagram
    class _DQN {
        +input_size: int
        +output_size: int
        +hidden_layers: int
        +feature_layer: Linear
        +value_layer: Linear
        +advantage_layer: Linear
        +forward(x): Tensor
    }
    class DuelingDQN {
        +n_actions: int
        +n_states: int
        +train_net: _DQN
        +target_net: _DQN
        +optimizer: RMSprop
        +memory: MEMORY_BUFFER_PER
        +learn_step_counter: int
        +epsilon: float
        +target_replace_iter: int
        +batch_size: int
        +gamma: float
        +choose_action(x): int
        +store_transition(s,a,r,s_): void
        +learn(): void
        +save(): void
        +load(path): void
    }
    _DQN <-- DuelingDQN
```

The main components in the implementation are:

1. `_DQN` - The neural network architecture
2. `DuelingDQN` - The agent implementation with action selection and learning methods
3. `MEMORY_BUFFER_PER` - Prioritized experience replay buffer
4. `SumTree` - Data structure for efficient prioritized sampling

Sources: [DuelingDQN/models.py:123-144](), [DuelingDQN/models.py:151-242]()

### Action Selection

The agent selects actions using an ε-greedy policy:

- With probability ε: select action with highest Q-value
- With probability 1-ε: select a random action

This balances exploration and exploitation, gradually shifting toward exploitation as training progresses.

Sources: [DuelingDQN/models.py:178-187]()

### Learning Process

The `learn` method implements the DQN update process:

1. Sample batch from experience replay buffer
2. Calculate current Q-values and target Q-values
3. Compute TD error and loss
4. Update network weights through backpropagation
5. Periodically update target network

Sources: [DuelingDQN/models.py:194-228]()

## Comparison with Other Methods

### DQN vs. Q-Learning

| Feature | DQN | Q-Learning |
|---------|-----|------------|
| State space | Continuous/high-dimensional | Discrete/tabular |
| Function approximation | Neural network | Lookup table |
| Sample efficiency | Uses experience replay | Single-use samples |
| Stability | Fixed Q-targets | N/A |
| Complexity | O(network size) | O(state space × action space) |

### DQN vs. Policy Gradient Methods

| Feature | DQN | Policy Gradient |
|---------|-----|-----------------|
| Learning target | Value function | Policy directly |
| Action space | Typically discrete | Discrete or continuous |
| Update mechanism | TD learning | REINFORCE/likelihood ratio |
| Sample efficiency | Higher (with experience replay) | Lower |
| Exploration | ε-greedy | Policy stochasticity |

Sources: [readme.md:177-199](), [readme.md:564-570]()

## Summary

DQN represents a significant advancement in reinforcement learning by successfully combining Q-learning with deep neural networks. The implementation in this repository includes essential features like experience replay and fixed Q-targets that make training stable, as well as extensions like Double DQN to improve performance. The algorithm has been a foundation for many more advanced methods in deep reinforcement learning.

Sources: [readme.md:319-413]()

---

# Page: Dueling DQN

# Dueling DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)

</details>



## Purpose and Scope

This document details the Dueling Deep Q-Network (Dueling DQN) implementation in the repository, focusing on its architecture and integration with Prioritized Experience Replay (PER). This page covers the specific neural network structure that characterizes Dueling DQN and how it differs from standard DQN architectures. For information about basic DQN implementation, see [Deep Q-Networks (DQN)](#2.2), and for details about Prioritized Experience Replay as a standalone component, see [Prioritized Experience Replay](#2.4).

## Dueling DQN Architecture

Dueling DQN enhances the standard DQN architecture by decomposing the Q-function into two separate components:

1. **Value function (V)**: Estimates the value of being in a given state
2. **Advantage function (A)**: Estimates the advantage of taking a specific action in that state

These components are then combined to form the Q-value estimates.

```mermaid
flowchart TD
    subgraph "Dueling DQN Network Architecture"
        I["Input State"] --> F["Feature Layer"]
        F --> VS["Value Stream"]
        F --> AS["Advantage Stream"]
        VS --> V["Value(state)"]
        AS --> A["Advantage(state, action)"]
        V --> Q["Q-Value"]
        A --> Q
    end
```

Sources: [DuelingDQN/models.py:123-144]()

The key innovation in Dueling DQN is in how these components are combined. Rather than simply adding V(s) and A(s,a), the implementation subtracts the mean of the advantage values to ensure identifiability:

```
Q(s,a) = V(s) + A(s,a) - mean(A(s,a))
```

This architecture provides several benefits:
- Better policy evaluation in states where actions don't affect outcomes significantly
- More stable learning by separating state value estimation from action advantages
- Improved learning efficiency, especially in environments with large action spaces

## Implementation Details

### Neural Network Architecture

The `_DQN` class implements the Dueling architecture with three main components:

```mermaid
classDiagram
    class _DQN {
        +int input_size
        +int output_size
        +int hidden_layers
        +nn.Linear feature_layer
        +nn.Linear value_layer
        +nn.Linear advantage_layer
        +forward(x: Tensor) Tensor
    }
```

Sources: [DuelingDQN/models.py:123-144]()

The neural network structure consists of:
1. A shared feature extraction layer
2. A value output branch that estimates state value (single output)
3. An advantage output branch that estimates action advantages (one per action)

The forward pass is implemented as:

```
feature1 = F.relu(self.feature_layer(x))
feature2 = F.relu(self.feature_layer(x))
value = self.value_layer(feature1)
advantage = self.advantage_layer(feature2)
return value + advantage - advantage.mean(dim=1, keepdim=True)
```

Note how the mean of the advantages is subtracted to ensure the advantage function has zero mean over actions.

Sources: [DuelingDQN/models.py:135-144]()

### Agent Implementation

The `DuelingDQN` class implements the complete agent with:

```mermaid
classDiagram
    class DuelingDQN {
        +int n_actions
        +int n_states
        +_DQN train_net
        +_DQN target_net
        +RMSprop optimizer
        +MEMORY_BUFFER_PER memory
        +int learn_step_counter
        +float epsilon
        +int target_replace_iter
        +int batch_size
        +float gamma
        +choose_action(x)
        +store_transition(s, a, r, s_)
        +learn()
        +save()
        +load(path: str)
    }
```

Sources: [DuelingDQN/models.py:151-242]()

The implementation follows the Double DQN structure with two networks:
- `train_net`: The primary network updated during training
- `target_net`: A periodically updated copy used for stable target value calculation

## Integration with Prioritized Experience Replay

This implementation combines Dueling DQN with Prioritized Experience Replay (PER) for more efficient learning. The PER component stores transitions with priorities based on their TD error, allowing more important transitions to be sampled more frequently.

```mermaid
flowchart TD
    subgraph "Dueling DQN with PER System"
        Agent["DuelingDQN Agent"] --> TrainNet["_DQN train_net"]
        Agent --> TargetNet["_DQN target_net"]
        Agent --> PER["MEMORY_BUFFER_PER"]
        PER --> SumTree["SumTree"]
        
        TrainNet --> Choose["choose_action()"]
        Agent --> Store["store_transition()"]
        Agent --> Learn["learn()"]
        
        Store --> PER
        Learn --> TrainNet
        Learn --> TargetNet
        Learn --> PER
    end
```

Sources: [DuelingDQN/models.py:11-116](), [DuelingDQN/models.py:151-242]()

The PER implementation uses a `SumTree` data structure for efficient sampling proportional to priority values. The memory buffer handles:
- Storing transitions with maximum priority for new experiences
- Sampling transitions based on their priorities
- Updating priorities based on TD errors

## Training Process

The training process follows these steps:

1. **Action Selection**: Choose actions using an ε-greedy policy based on the current network
2. **Experience Collection**: Store transitions (state, action, reward, next_state) in the PER buffer
3. **Batch Sampling**: Sample a batch of transitions based on their priorities
4. **Network Update**:
   - Calculate TD errors
   - Update network weights
   - Update transition priorities based on new TD errors
5. **Target Network Update**: Periodically copy weights from train_net to target_net

```mermaid
sequenceDiagram
    participant Agent as "DuelingDQN Agent"
    participant Environment as "Environment"
    participant Memory as "PER Memory"
    participant Networks as "Neural Networks"
    
    Agent->>Networks: Initialize train and target networks
    loop Training Loop
        Agent->>Networks: Get action from current state (ε-greedy)
        Agent->>Environment: Execute action
        Environment->>Agent: Return next state, reward
        Agent->>Memory: Store transition with max priority
        
        alt Learn Step
            Agent->>Memory: Sample batch based on priorities
            Agent->>Networks: Calculate Q-values and targets
            Agent->>Networks: Update train network
            Agent->>Memory: Update transition priorities
            
            alt target_replace_iter steps
                Agent->>Networks: Update target network
            end
        end
    end
```

Sources: [DuelingDQN/models.py:178-228]()

## Usage Example

The implementation provides methods for:
- Selecting actions: `choose_action()`
- Storing experiences: `store_transition()`
- Learning from experiences: `learn()`
- Saving/loading models: `save()` and `load()`

The agent can be initialized with parameters controlling learning rate, memory size, target network update frequency, batch size, discount factor, and exploration rate.

## Performance Considerations

According to the repository documentation, Dueling DQN with PER achieves good results relatively quickly, though the initial experience collection phase can be time-consuming. Pre-trained parameters are available in the repository to accelerate testing.

Sources: [DuelingDQN/readme.md:11-16]()

## Code Implementation Highlights

The key features of this implementation include:

1. A clear separation of value and advantage streams in the network architecture
2. Integration with PER for more efficient learning
3. Double DQN-style target network for stable learning
4. Proper aggregation of value and advantage streams with mean normalization

The implementation serves as an excellent example of combining multiple DQN enhancements (Dueling architecture, Double DQN mechanism, and PER) into a single efficient agent.

---

# Page: Prioritized Experience Replay

# Prioritized Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py)

</details>



## Purpose and Scope

This document details the implementation of Prioritized Experience Replay (PER) within the Reinforcement Learning repository. PER is a sampling technique that improves learning efficiency by prioritizing important experiences instead of uniformly sampling from a replay buffer. This page examines how PER is implemented across different algorithms, its key components, and how it enhances learning performance.

For information about standard experience replay buffers, see [Experience Replay Variations](#6.2).

## Overview

Prioritized Experience Replay addresses a fundamental limitation of uniform random sampling in standard experience replay: not all experiences are equally valuable for learning. PER assigns priority to transitions based on their temporal difference (TD) error, sampling high-priority experiences more frequently.

```mermaid
flowchart TD
    subgraph "Standard Experience Replay"
        ERS["Uniform Random Sampling"]
    end
    
    subgraph "Prioritized Experience Replay"
        PES["Priority-Based Sampling"]
        PT["TD Error Prioritization"]
        ISW["Importance Sampling Weights"]
    end
    
    ERS --> PES
    PT --> PES
    PES --> ISW
```

Sources: [DuelingDQN/models.py:70-116](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:100-179]()

## Key Components

### SumTree Data Structure

PER uses a binary tree structure called a SumTree to efficiently store and sample transitions based on their priorities. The SumTree enables O(log n) operations for updating priorities and sampling.

```mermaid
flowchart TD
    subgraph "SumTree Structure"
        root["Root Node (Sum of all priorities)"]
        L1N1["Internal Node L1-1"] 
        L1N2["Internal Node L1-2"]
        L2N1["Leaf Node (Priority 1)"]
        L2N2["Leaf Node (Priority 2)"]
        L2N3["Leaf Node (Priority 3)"]
        L2N4["Leaf Node (Priority 4)"]
        
        root --> L1N1
        root --> L1N2
        L1N1 --> L2N1
        L1N1 --> L2N2
        L1N2 --> L2N3
        L1N2 --> L2N4
        
        L2N1 -.- D1["Transition Data"]
        L2N2 -.- D2["Transition Data"]
        L2N3 -.- D3["Transition Data"]
        L2N4 -.- D4["Transition Data"]
    end
```

Sources: [DuelingDQN/models.py:12-66](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:41-97]()

### Priority Calculation

The priority of a transition is determined by its TD error (the difference between expected and actual returns). Higher errors indicate more "surprising" transitions that contain potentially valuable information.

### Importance Sampling Weights

Since prioritized sampling introduces bias (it changes the distribution of experiences), importance sampling weights are used to correct this bias during network updates.

```mermaid
flowchart LR
    subgraph "PER Sampling Process"
        direction LR
        A["Calculate Priorities from TD Errors"] --> B["Store in SumTree"]
        B --> C["Sample Based on Priority"]
        C --> D["Calculate Importance Sampling Weights"]
        D --> E["Use Weights in Loss Calculation"]
        E --> F["Update Priorities"]
        F --> A
    end
```

Sources: [DuelingDQN/models.py:86-116](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:160-179]()

## Implementation Details

### SumTree Implementation

The repository implements the SumTree data structure with the following key operations:

1. **Add**: Adds a new transition with a priority value
2. **Update**: Updates the priority of an existing transition
3. **Get Leaf**: Retrieves a transition based on a sampled value

These operations enable efficient priority-based sampling from the replay buffer.

```mermaid
classDiagram
    class SumTree {
        +capacity: int
        +tree: array
        +data: array
        +data_pointer: int
        +add(priority, data)
        +update(tree_idx, priority)
        +get_leaf(value)
        +total_priority: property
    }
```

Sources: [DuelingDQN/models.py:12-66](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:41-97]()

### PER in DuelingDQN

The DuelingDQN implementation uses PER through the `MEMORY_BUFFER_PER` class, which manages the prioritized replay buffer:

```mermaid
classDiagram
    class MEMORY_BUFFER_PER {
        +epsilon: float
        +alpha: float
        +beta: float
        +beta_increment_per_sampling: float
        +abs_err_upper: float
        +Sumtree: SumTree
        +store(transition)
        +sample(n)
        +batch_update(tree_idx, abs_errors)
    }
    
    MEMORY_BUFFER_PER --> SumTree
    
    class DuelingDQN {
        +n_actions: int
        +n_states: int
        +train_net: _DQN
        +target_net: _DQN
        +optimizer: Optimizer
        +memory: MEMORY_BUFFER_PER
        +learn_step_counter: int
        +choose_action(x)
        +store_transition(s, a, r, s_)
        +learn()
    }
    
    DuelingDQN --> MEMORY_BUFFER_PER
```

Key aspects of the DuelingDQN PER implementation:

- Uses alpha (α=0.6) to control the degree of prioritization
- Uses beta (β=0.4) for importance sampling weights with incremental annealing
- Sets an upper bound on error for stability
- Updates priorities based on TD errors in the learning step

Sources: [DuelingDQN/models.py:151-242](), [DuelingDQN/models.py:70-116]()

### PER in SAC with Prioritized Experience Replay

The SAC implementation uses PER through the `ProritizedExperienceReplay` class:

```mermaid
classDiagram
    class ProritizedExperienceReplay {
        +clipped_abs_error: float
        +batch_size: int
        +beta_increment: float
        +epsilon: float
        +alpha: float
        +beta: float
        +tree: SumTree
        +store_transition(state, action, reward, state_, done)
        +sample_buffer()
        +batch_update(tree_idx, abs_errors)
    }
    
    ProritizedExperienceReplay --> SumTree
    
    class Agent {
        +memory: ProritizedExperienceReplay
        +actor: Actor
        +critic1: Critic
        +critic2: Critic
        +target_critic1: Critic
        +target_critic2: Critic
        +_update_network()
        +learn()
    }
    
    Agent --> ProritizedExperienceReplay
    Agent --> Actor
    Agent --> Critic
```

The SAC implementation includes:

- Configurable alpha, beta, and beta increment values through settings.yaml
- TD error calculation from both critics: `prios = abs((tderr1+tderr2)/2+1e-5)`
- Importance sampling weights applied to the critic loss functions

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:100-179](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:142-395](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml:37-44]()

## Sampling Process

The PER sampling process follows these steps:

1. **Initialization**: Create an empty SumTree with predefined capacity
2. **Storage**: When storing transitions, assign them maximum priority (for new transitions)
3. **Sampling**:
   - Divide the priority range into batch_size segments
   - Sample a value from each segment
   - Retrieve the corresponding transitions using the SumTree
   - Calculate importance sampling weights to correct the bias
4. **Priority Update**: After network updates, recalculate priorities based on TD errors

```mermaid
flowchart TD
    subgraph "PER Sampling Algorithm"
        A["1. Initialize Memory Buffer with SumTree"] --> B["2. Store Transition with Maximum Priority"]
        B --> C["3. Sample Batch Using Priority Segments"]
        C --> D["4. Calculate Importance Sampling Weights"]
        D --> E["5. Update Network Using Weighted Loss"]
        E --> F["6. Update Priorities Based on New TD Errors"]
        F --> B
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:140-171](), [DuelingDQN/models.py:89-108]()

## Configuration Parameters

PER implementations in the repository use several hyperparameters that can be adjusted:

| Parameter | Description | Default Value (SAC) | Default Value (DQN) |
|-----------|-------------|---------------------|---------------------|
| alpha | Controls degree of prioritization | 0.6 | 0.6 |
| beta | Controls importance sampling | 0.4 | 0.4 |
| beta_increment | Annealing rate for beta | 0.0001 | 0.001 |
| epsilon | Small constant to avoid zero priority | 1.0e-5 | 0.01 |
| clipped_abs_error | Upper bound for TD error | 1.0 | 1.0 |

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml:37-44](), [DuelingDQN/models.py:71-75]()

## Integration with Learning Algorithms

PER is integrated into the learning process in both DuelingDQN and SAC:

### DuelingDQN with PER

In DuelingDQN, the PER is integrated in the `learn()` method:

1. Sample batch with priorities and importance weights
2. Calculate TD errors
3. Weight losses by importance sampling weights
4. Update transition priorities based on new TD errors

Sources: [DuelingDQN/models.py:194-228]()

### SAC with PER

In SAC, PER is integrated in the `_update_network()` method:

1. Sample batch with priorities and weights
2. Apply importance sampling weights to critic losses
3. Update priorities based on TD errors from both critics

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:297-405]()

## Advantages and Limitations

### Advantages

- More efficient use of replay memory
- Faster learning by focusing on important transitions
- Improved performance in environments with sparse rewards

### Limitations

- Additional computational overhead for priority management
- Requires tuning of additional hyperparameters
- Can potentially overfit to a subset of experiences

## Conclusion

Prioritized Experience Replay is a powerful enhancement to standard experience replay that significantly improves sample efficiency by focusing learning on the most informative transitions. The repository implements PER for both value-based methods (DuelingDQN) and actor-critic methods (SAC), demonstrating its versatility across different reinforcement learning approaches.

---

# Page: Policy-Based Methods

# Policy-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [QLearningReconstruction/Maze_env.py](QLearningReconstruction/Maze_env.py)
- [QLearningReconstruction/QLearningAlgorithmUpdate.py](QLearningReconstruction/QLearningAlgorithmUpdate.py)
- [QLearningReconstruction/RL_brain.py](QLearningReconstruction/RL_brain.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides an overview of policy-based reinforcement learning methods implemented in the repository. Unlike value-based methods that learn a value function to derive a policy (see [Value-Based Methods](#2)), policy-based methods directly learn a policy function that maps states to actions or action probabilities. These methods are particularly effective for continuous action spaces and when stochastic policies are required.

## Introduction to Policy-Based Methods

Policy-based methods learn to directly optimize a policy function π(a|s) that maps states to action probabilities. The central goal is to find policy parameters θ that maximize the expected return.

Unlike value-based methods which learn "how good" each action is in a state via Q-values, policy-based methods learn "what to do" directly. This approach provides several advantages:

- Better handling of continuous action spaces
- Can learn stochastic policies
- Can converge more reliably in certain environments
- More effective in high-dimensional action spaces

### Policy Function and Policy Gradient

A policy function π(a|s) outputs:
- A probability distribution over actions for stochastic policies
- A specific action for deterministic policies (sometimes written as μ(s))

The objective function J(θ) represents the expected value of following policy π:

```
J(θ) = E[V(s;θ)] = E[Σ π(a|s;θ)Q_π(s,a)]
```

The policy gradient is the direction in parameter space that maximizes this objective:

```
∇_θJ(θ) = E[∇_θlog(π(a|s;θ)) · Q_π(s,a)]
```

This forms the foundation of policy gradient methods implemented in the repository.

Sources: [readme.md:522-563](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:522-563)

## Policy-Based Methods Taxonomy

Policy Gradient diagram showing the relationship between implemented algorithms:

```mermaid
flowchart TD
    PG["Policy Gradient (PG)"]
    TRPO["Trust Region Policy Optimization"]
    PPO["Proximal Policy Optimization"]
    DPPO["Distributed PPO"]
    
    PG --> TRPO
    TRPO --> PPO
    PPO --> DPPO
    
    PG -.-> "Actor-Critic Methods"
    
    style PG fill:white,stroke:black
    style TRPO fill:white,stroke:black
    style PPO fill:white,stroke:black
    style DPPO fill:white,stroke:black
```

Sources: [readme.md:18-42](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:18-42)

## Policy Gradient (PG)

Policy Gradient is the foundational policy-based algorithm in the repository. It directly optimizes the policy parameters using gradient ascent on the expected return.

### Core Concept

The algorithm updates policy parameters proportionally to the policy gradient:

```
θ ← θ + α∇_θJ(θ)
```

where the policy gradient is approximated as:

```
∇_θJ(θ) ≈ ∇_θlog(π(a_t|s_t;θ)) · G_t
```

G_t is the return (discounted sum of rewards) from time step t.

### Policy Gradient Algorithm Flow

```mermaid
graph TD
    subgraph "Policy Gradient Implementation"
        Init["Initialize Policy Parameters θ"] --> Collect["Collect Trajectory"]
        Collect --> State["Observe State s_t"]
        State --> PolicyNetwork["Policy Network: π(a|s_t;θ)"]
        PolicyNetwork --> Action["Sample Action a_t"]
        Action --> Execute["Execute a_t"]
        Execute --> Reward["Observe Reward r_t"]
        Execute --> NextState["Observe Next State s_t+1"]
        NextState --> IsTerminal{"Terminal State?"}
        IsTerminal -- "No" --> State
        IsTerminal -- "Yes" --> Returns["Calculate Returns G_t"]
        Returns --> UpdatePolicy["Update θ = θ + α·∇_θlog(π(a_t|s_t;θ))·G_t"]
        UpdatePolicy --> Collect
    end
```

### Baseline for Variance Reduction

To reduce variance in policy gradients, a baseline b (often V(s)) is subtracted:

```
∇_θJ(θ) ≈ ∇_θlog(π(a_t|s_t;θ)) · (G_t - b)
```

This leads to using advantage functions like A(s,a) = Q(s,a) - V(s), which form the basis for advanced methods like A2C.

Sources: [readme.md:652-772](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:652-772)

## Trust Region Policy Optimization (TRPO)

TRPO addresses the step size problem in policy gradient methods by enforcing a constraint on the policy update to prevent large, destructive changes.

### Core Concept

TRPO solves the optimization problem:

```
maximize_θ' E[π_θ'(a|s)/π_θ(a|s) · A_π_θ(s,a)]
subject to KL(π_θ', π_θ) ≤ δ
```

where KL is the Kullback-Leibler divergence measuring how much the new policy differs from the old one.

### Implementation Note

The repository readme notes that the TRPO implementation may not be fully debugged:

> 此外，`TRPO`我似乎没有搞懂，代码并没有调试，请不要运行TRPO的代码。

Sources: [readme.md:10](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:10), [ProximalPolicyOptimization(PPO)/readme.md:46-56](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/ProximalPolicyOptimization(PPO)/readme.md:46-56)

## Proximal Policy Optimization (PPO)

PPO is a simpler alternative to TRPO that achieves similar performance by using a clipped objective function instead of a KL divergence constraint.

### Core Concept

PPO uses the clipped objective:

```
L^CLIP(θ) = E[min(r_t(θ)·A_t, clip(r_t(θ), 1-ε, 1+ε)·A_t)]
```

where r_t(θ) = π_θ(a_t|s_t)/π_θ_old(a_t|s_t) is the probability ratio between the new and old policies, and ε is a hyperparameter (often 0.2).

### PPO Architecture and Implementation

```mermaid
flowchart TD
    subgraph "PPO Implementation"
        State["State s_t"] --> ActorNetwork["Actor Network: π_θ(a|s)"]
        State --> CriticNetwork["Critic Network: V_θ(s)"]
        
        ActorNetwork --> ActionDist["Action Distribution"]
        ActionDist --> Action["Sample Action a_t"]
        Action --> Environment["Environment"]
        Environment --> Reward["Reward r_t"]
        Environment --> NextState["Next State s_t+1"]
        
        Trajectory["Collect Batch of Experiences"] --> Advantage["Calculate Advantages A_t"]
        CriticNetwork --> Advantage
        Reward --> Advantage
        
        OldActor["Old Policy π_θ_old"] --> ProbRatio["Compute Ratio r_t(θ)=π_θ(a_t|s_t)/π_θ_old(a_t|s_t)"]
        ActorNetwork --> ProbRatio
        
        ProbRatio --> ClipObj["Clipped Objective: min(r_t(θ)·A_t, clip(r_t(θ),1-ε,1+ε)·A_t)"]
        Advantage --> ClipObj
        
        ClipObj --> UpdateActor["Update Actor Network"]
        Advantage --> UpdateCritic["Update Critic Network"]
        
        UpdateActor --> ActorNetwork
        UpdateCritic --> CriticNetwork
    end
```

### Implementation Details

The repository contains two PPO implementations:
1. PPOMedium: Implementation based on a Medium article, designed for continuous action spaces
2. PPOGitHub: Implementation based on a GitHub repository, restructured for readability, includes entropy regularization, and works with discrete action spaces

Both implementations focus on PPO-Clip, which is the most common PPO variant introduced by OpenAI.

### Testing Environments

The PPO implementation has been tested on:
- BipedalWalker-v3
- LunarLanderContinuous-v2
- LunarLander-v2

The implementations note that PPO can sometimes get stuck in local minima in these environments.

Sources: [ProximalPolicyOptimization(PPO)/readme.md:1-45](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/ProximalPolicyOptimization(PPO)/readme.md:1-45)

## Distributed PPO (DPPO)

DPPO extends PPO to distributed training environments to speed up learning and improve stability.

### Core Concept

The key enhancement in DPPO is the parallel collection of experiences across multiple agents, which:
- Speeds up data collection
- Provides more diverse experiences
- Improves stability by averaging gradients

### Implementation Architecture

```mermaid
flowchart TD
    subgraph "DPPO Architecture"
        GlobalActor["Global Actor Network"]
        GlobalCritic["Global Critic Network"]
        
        subgraph "Worker 1"
            Actor1["Local Actor Copy"]
            Critic1["Local Critic Copy"]
            Env1["Environment 1"]
            Buffer1["Experience Buffer 1"]
            
            Actor1 --> Env1
            Env1 --> Buffer1
            Critic1 --> Buffer1
        end
        
        subgraph "Worker 2"
            Actor2["Local Actor Copy"]
            Critic2["Local Critic Copy"]
            Env2["Environment 2"]
            Buffer2["Experience Buffer 2"]
            
            Actor2 --> Env2
            Env2 --> Buffer2
            Critic2 --> Buffer2
        end
        
        GlobalActor --> Actor1
        GlobalActor --> Actor2
        GlobalCritic --> Critic1
        GlobalCritic --> Critic2
        
        Buffer1 --> Gradients1["Compute Gradients"]
        Buffer2 --> Gradients2["Compute Gradients"]
        
        Gradients1 --> AverageGradients["Average Gradients"]
        Gradients2 --> AverageGradients
        
        AverageGradients --> UpdateGlobal["Update Global Networks"]
        UpdateGlobal --> GlobalActor
        UpdateGlobal --> GlobalCritic
    end
```

The distributed approach allows DPPO to collect more diverse experiences and achieve faster convergence compared to standard PPO.

Sources: [readme.md:38](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:38)

## Importance Sampling for Off-Policy Learning

Policy-based methods are typically on-policy, requiring new data collection after each policy update. The repository describes importance sampling as a technique to make these methods more sample-efficient.

### Core Concept

Importance sampling allows using data collected with an old policy to update a new policy:

```
E_π_new[f(x)] = E_π_old[f(x) · π_new(x)/π_old(x)]
```

This concept is particularly important for understanding PPO, which uses a modified importance sampling approach through its clipped objective function.

```mermaid
flowchart LR
    subgraph "On-Policy vs Off-Policy with Importance Sampling"
        OnPolicy["On-Policy: Collect data with π_θ, update π_θ"]
        OffPolicy["Off-Policy: Collect data with π_θ_old, update π_θ using importance sampling"]
        
        OnPolicy --> CollectOnPolicy["Collect experiences"]
        CollectOnPolicy --> UpdateOnPolicy["Update policy"]
        UpdateOnPolicy --> NewPolicy["New policy π_θ'"]
        NewPolicy --> CollectOnPolicy
        
        OffPolicy --> CollectOffPolicy["Collect experiences with π_θ"]
        CollectOffPolicy --> StoreBuff["Store in buffer"]
        StoreBuff --> UpdateOffPolicy["Update policy using π_θ(a|s)/π_θ_old(a|s)"]
        UpdateOffPolicy --> NewPolicyOff["New policy π_θ'"]
        NewPolicyOff -.-> StoreBuff
    end
```

Importance sampling addresses the inefficiency of policy-based methods by allowing data reuse, which is a key component in modern policy optimization algorithms.

Sources: [ProximalPolicyOptimization(PPO)/readme.md:25-34](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/ProximalPolicyOptimization(PPO)/readme.md:25-34)

## Comparison with Value-Based Methods

To better understand where policy-based methods fit in the reinforcement learning landscape, here's a comparison with value-based methods:

| Aspect | Value-Based Methods | Policy-Based Methods |
|--------|-------------------|---------------------|
| Learning Target | Learn value function (Q-values) | Learn policy function directly |
| Action Selection | Derived from values (e.g., ε-greedy) | Directly sampled from policy |
| Action Space | Better for discrete, challenging for continuous | Natural for both discrete and continuous |
| Exploration | Through action selection strategy (e.g., ε-greedy) | Built into the stochastic policy |
| Updates | Usually off-policy (can reuse old data) | Traditionally on-policy, but can use importance sampling |
| Implementation Examples | Q-learning, DQN, SARSA | Policy Gradient, TRPO, PPO |

While value-based methods aim to find the optimal action indirectly through value estimation, policy-based methods directly model and optimize the policy function, offering advantages in certain problem domains.

Sources: [readme.md:176-520](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:176-520), [readme.md:522-563](https://github.com/Phoenix-Shen/ReinforcementLearning/blob/main/readme.md:522-563)

---

# Page: Policy Gradient

# Policy Gradient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [QLearningReconstruction/Maze_env.py](QLearningReconstruction/Maze_env.py)
- [QLearningReconstruction/QLearningAlgorithmUpdate.py](QLearningReconstruction/QLearningAlgorithmUpdate.py)
- [QLearningReconstruction/RL_brain.py](QLearningReconstruction/RL_brain.py)
- [readme.md](readme.md)

</details>



Policy Gradient is an important policy-based reinforcement learning algorithm that directly learns a policy function instead of learning a value function first. This page explains the theory behind Policy Gradient methods, their implementation in the repository, and how they differ from value-based methods like [Q-Learning](#2.1) and [DQN](#2.2).

For information about more advanced policy-based methods, see [Trust Region Policy Optimization (TRPO)](#3.2) and [Proximal Policy Optimization (PPO)](#3.3). For methods that combine policy gradients with value functions, see [Actor-Critic Methods](#4).

## Theory of Policy Gradient

Policy Gradient methods aim to optimize a parameterized policy directly. Unlike value-based methods that learn Q-values and derive a policy from them, Policy Gradient methods learn the policy function π(a|s;θ) with parameters θ that directly map states to action probabilities.

The core idea is to adjust policy parameters in the direction of greater expected reward:

```mermaid
flowchart TD
    subgraph "Policy Gradient Core Concept"
        A["Initial Policy Parameters θ"] --> B["Execute Policy π(a|s;θ)"]
        B --> C["Collect Trajectories<br>(State-Action-Reward Sequences)"]
        C --> D["Calculate Returns<br>and Policy Gradients"]
        D --> E["Update Policy Parameters<br>in Direction of Greater Reward"]
        E --> B
    end
```

Sources: readme.md:656-710

### Policy Function and Objective

The policy function π(a|s;θ) is a probability distribution over actions given a state, parameterized by θ. The goal is to maximize the expected return:

J(θ) = E[∑ᵧᵗrt]

Where:
- J(θ) is the expected return starting from initial state
- γ is the discount factor 
- rt is the reward at time step t

The Policy Gradient theorem gives us the gradient of this objective:

∇θJ(θ) = E[∇θlog(π(a|s;θ)) · Qπ(s,a)]

This gradient tells us how to adjust the policy parameters to increase expected rewards.

Sources: readme.md:680-701

### REINFORCE Algorithm

The simplest Policy Gradient algorithm is REINFORCE, which uses the following update rule:

θ ← θ + α · Gt · ∇θlog(π(at|st;θ))

Where:
- Gt is the return (cumulative discounted reward) from time step t
- α is the learning rate
- ∇θlog(π(at|st;θ)) is the gradient of the log policy

```mermaid
flowchart LR
    subgraph "REINFORCE Algorithm"
        A["Collect Episode<br>s₁,a₁,r₁,...,sₙ,aₙ,rₙ"] --> B["Calculate Returns Gₜ<br>for each time step t"]
        B --> C["Update Policy Parameters<br>θ ← θ + α·Gₜ·∇θlog(π(aₜ|sₜ;θ))"]
        C --> A
    end
```

Sources: readme.md:723-739

### REINFORCE with Baseline

To reduce the high variance of the REINFORCE algorithm, a baseline function b(s) can be subtracted from the return:

θ ← θ + α · (Gt - b(st)) · ∇θlog(π(at|st;θ))

A common choice for the baseline is the state value function V(s), which estimates the expected return from state s. This approach requires maintaining a separate value network V(s;w) parameterized by w.

```mermaid
flowchart TD
    subgraph "Policy Gradient with Baseline"
        A["State s"] --> B["Policy Network π(a|s;θ)"]
        A --> C["Value Network V(s;w)"]
        B --> D["Action a"]
        D --> E["Environment"]
        E --> F["Reward r, Next State s'"]
        F --> G["Calculate Advantage<br>A = G - V(s;w)"]
        G --> H["Update Policy<br>θ ← θ + α·A·∇θlog(π(a|s;θ))"]
        G --> I["Update Value Network<br>w ← w - β·(V(s;w) - G)·∇wV(s;w)"]
    end
```

Sources: readme.md:742-786

## Mathematical Foundation

Policy Gradient methods are built on solid mathematical foundations:

### The Log-Derivative Trick

The policy gradient relies on a mathematical trick called the log-derivative trick:

∇θπ(a|s;θ) = π(a|s;θ) · ∇θlog(π(a|s;θ))

This allows us to write the gradient as an expectation that can be estimated with samples.

### Advantage Function

The advantage function A(s,a) = Q(s,a) - V(s) can replace Q(s,a) in the policy gradient formula to reduce variance while maintaining the same expected gradient:

∇θJ(θ) = E[∇θlog(π(a|s;θ)) · A(s,a)]

This forms the basis for more advanced methods like Actor-Critic.

Sources: readme.md:570-616

## Implementation Architecture

The Policy Gradient implementation follows a modular architecture similar to other algorithms in the repository:

```mermaid
classDiagram
    class "PolicyGradient" {
        +__init__(feature_dim, action_dim, lr, gamma)
        +choose_action(state)
        +store_transition(s, a, r)
        +learn()
        -build_net()
        -discount_and_norm_rewards()
    }
    
    class "Environment" {
        +step(action)
        +reset()
        +render()
    }
    
    class "TrainingLoop" {
        +train()
        +test()
    }
    
    PolicyGradient --> Environment: interacts with
    TrainingLoop --> PolicyGradient: manages
    TrainingLoop --> Environment: controls
```

The implementation contains three main components:

1. **Policy Network**: Directly maps states to action probabilities
2. **Episode Memory**: Stores transitions (state, action, reward) for an entire episode
3. **Update Mechanism**: Calculates returns and policy gradients for batch updates

Unlike value-based methods such as DQN which require target networks and experience replay, Policy Gradient is an on-policy method that updates directly from collected trajectories.

Sources: readme.md:655-664, 699-710

## Advantages and Limitations

### Advantages
- Can learn stochastic policies (important for some environments)
- Naturally handles continuous action spaces
- Directly optimizes the performance metric we care about
- Provides better convergence properties than value-based methods in some cases

### Limitations
- High variance in gradient estimates
- Sample inefficient compared to some value-based methods
- Requires careful hyperparameter tuning
- Can get stuck in local optima

This is why more advanced methods like [TRPO](#3.2) and [PPO](#3.3) have been developed to address these limitations.

Sources: readme.md:562-570

## Relationship to Other Algorithms

Policy Gradient forms the foundation for many advanced policy-based methods:

| Algorithm | Relationship to Policy Gradient |
|-----------|----------------------------------|
| REINFORCE | Basic Policy Gradient algorithm using Monte Carlo returns |
| REINFORCE with baseline | PG with value function as variance-reducing baseline |
| Actor-Critic | PG with value function for bootstrapped updates instead of Monte Carlo returns |
| TRPO | PG with trust region constraint to limit policy changes |
| PPO | Simplified version of TRPO using clipped objective function |
| DDPG | Deterministic variant of PG for continuous action spaces |

Sources: readme.md:640-654

## Usage Example

To use the Policy Gradient implementation for training an agent:

1. Initialize the Policy Gradient agent with appropriate hyperparameters
2. For each episode:
   - Reset the environment
   - For each step in the episode:
     - Choose an action based on current policy
     - Execute the action and observe the reward and next state
     - Store the transition
   - At the end of the episode, update the policy

The algorithm stores entire trajectories before updating, making it an episodic algorithm rather than a step-by-step one like Q-learning.

Sources: readme.md:710-737

## Key Differences from Value-Based Methods

Policy Gradient differs from value-based methods in several key ways:

1. **Direct Policy Optimization**: Learns policy function directly instead of deriving it from values
2. **Stochastic Policies**: Naturally outputs probability distributions over actions
3. **Continuous Action Spaces**: Handles continuous actions more naturally
4. **On-Policy Learning**: Updates from data collected under the current policy
5. **Delayed Updates**: Updates parameters after complete episodes rather than after each step

Sources: readme.md:522-528, 554-559

These characteristics make Policy Gradient particularly suitable for certain types of problems, especially those with continuous action spaces or where stochastic policies are beneficial.

---

# Page: Trust Region Policy Optimization (TRPO)

# Trust Region Policy Optimization (TRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TrustRegionPolicyOptimization(TRPO)/arguments.py](TrustRegionPolicyOptimization(TRPO)/arguments.py)
- [TrustRegionPolicyOptimization(TRPO)/main.py](TrustRegionPolicyOptimization(TRPO)/main.py)
- [TrustRegionPolicyOptimization(TRPO)/model.py](TrustRegionPolicyOptimization(TRPO)/model.py)
- [TrustRegionPolicyOptimization(TRPO)/readme.md](TrustRegionPolicyOptimization(TRPO)/readme.md)
- [TrustRegionPolicyOptimization(TRPO)/running_filter.py](TrustRegionPolicyOptimization(TRPO)/running_filter.py)

</details>



## Purpose and Scope

This document details the implementation of Trust Region Policy Optimization (TRPO) in the codebase. TRPO is a policy optimization algorithm for reinforcement learning that addresses the issue of choosing appropriate learning rates or update step sizes in policy gradient methods. It provides more stable and consistent learning compared to vanilla policy gradient approaches by constraining policy updates to a "trust region."

For information about basic policy gradient methods, see [Policy Gradient](#3.1). For a simpler and more practical alternative to TRPO, see [Proximal Policy Optimization (PPO)](#3.3).

## Key Concepts and Theory

TRPO improves upon standard policy gradient methods by introducing three key techniques:

1. Using the old policy's state distribution to approximate the new policy's state distribution
2. Applying importance sampling for action distributions
3. Using average KL divergence instead of maximum KL divergence to define the trust region

The fundamental idea is to optimize a surrogate objective function while ensuring the new policy doesn't deviate too far from the old one.

```mermaid
flowchart TD
    subgraph "TRPO Conceptual Flow"
        A["Old Policy πθold"] --> B["Collect Trajectories"]
        B --> C["Compute Advantages"]
        C --> D["Formulate Surrogate Objective"]
        D --> E["Compute Policy Gradient"]
        E --> F["Apply KL Constraint"]
        F --> G["Conjugate Gradient & Line Search"]
        G --> H["Update Policy to πθnew"]
        H --> I["Update Value Function"]
        I --> |"Next Iteration"| A
    end
```

Sources: [TrustRegionPolicyOptimization(TRPO)/readme.md:61-95](), [TrustRegionPolicyOptimization(TRPO)/model.py:165-222]()

### Trust Region Concept

The trust region defines a neighborhood around the current policy parameters where we expect our surrogate objective to be a good approximation of the true objective. This is enforced by constraining the KL divergence between the new and old policies:

```mermaid
graph TD
    subgraph "Trust Region Constraint"
        current["Current Policy (θold)"]
        region["Trust Region<br/>KL(πold, πnew) ≤ δ"]
        optimal["Optimal Policy<br/>in Trust Region"]
        
        current --- region
        region --- optimal
    end
    
    subgraph "Mathematical Formulation"
        obj["Maximize: L(θ) = E[ratio × Advantage]"]
        constraint["Subject to: KL(πθold, πθ) ≤ δ"]
    end
```

Sources: [TrustRegionPolicyOptimization(TRPO)/readme.md:36-46](), [TrustRegionPolicyOptimization(TRPO)/model.py:237-258]()

## Implementation Architecture

### Actor-Critic Network Structure

The implementation uses an Actor-Critic architecture where:
- The Actor outputs action mean and standard deviation (for continuous action spaces)
- The Critic estimates state values

```mermaid
classDiagram
    class ActorCritic {
      +actor: Actor
      +critic: Critic
      +forward(state): tuple
    }
    
    class Actor {
      +feature_layer: Sequential
      +action_mean: Linear
      +sigma_log: Parameter
      +forward(state): tuple
    }
    
    class Critic {
      +value_net: Sequential
      +forward(state): Tensor
    }
    
    ActorCritic --> Actor: contains
    ActorCritic --> Critic: contains
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:16-62]()

### TRPO Agent Implementation

The `trpo_agent` class orchestrates the entire learning process, including data collection, policy updates, and value function optimization.

```mermaid
flowchart LR
    subgraph "TRPO Agent Components"
        net["ActorCritic Network"]
        old_net["Old ActorCritic Network"]
        optimizer["Critic Optimizer"]
        running_state["State Normalizer"]
    end
    
    subgraph "Key Methods"
        learn["learn()"]
        update["_update_network()"]
        surrogate["_get_surrogate_loss()"]
        conjugate["_conjugated_gradient()"]
        fisher["_fisher_vector_product()"]
        kl["_get_kl()"]
        line_search["_line_search()"]
    end
    
    learn --> update
    update --> surrogate
    update --> conjugate
    conjugate --> fisher
    fisher --> kl
    update --> line_search
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:66-300]()

## Algorithm Workflow

### Learning Process

The learning process consists of collecting trajectories, computing advantages, and updating the policy and value function while respecting the trust region constraint.

```mermaid
sequenceDiagram
    participant Agent as trpo_agent
    participant Environment as env
    participant Actor as actor network
    participant Critic as critic network
    
    loop For each update
        Agent->>Environment: Reset environment
        loop For nsteps iterations
            Agent->>Actor: Get action distribution (mean, std)
            Agent->>Environment: Execute action
            Environment->>Agent: Return observation, reward, done
            Agent->>Agent: Store trajectory data
        end
        Agent->>Agent: Compute advantages
        Agent->>Agent: Backup current policy to old_net
        Agent->>Agent: Compute surrogate loss
        Agent->>Agent: Compute policy gradient
        Agent->>Agent: Compute Fisher-vector product
        Agent->>Agent: Apply conjugate gradient
        Agent->>Agent: Perform line search
        Agent->>Actor: Update policy parameters
        loop For vf_itrs iterations
            Agent->>Critic: Update value function
        end
    end
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:92-168](), [TrustRegionPolicyOptimization(TRPO)/model.py:170-222]()

### Policy Update Mechanism

The policy update in TRPO is more complex than standard gradient descent. It involves:

1. Computing the surrogate loss
2. Calculating the natural gradient using conjugate gradient
3. Determining the optimal step size with line search
4. Applying the update while respecting the KL constraint

This is handled in the `_update_network` method:

```mermaid
flowchart TD
    surr["Calculate Surrogate Loss"]
    grad["Compute Gradient"]
    flat["Flatten Gradient"]
    conj["Apply Conjugate Gradient"]
    scale["Scale Step Size"]
    line["Perform Line Search"]
    update["Update Policy Parameters"]
    
    surr --> grad
    grad --> flat
    flat --> conj
    conj --> scale
    scale --> line
    line --> update
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:170-222](), [TrustRegionPolicyOptimization(TRPO)/model.py:224-300]()

## Key Implementation Details

### Surrogate Loss Calculation

The surrogate loss is a modified version of the policy gradient objective that uses importance sampling to account for the difference between the old and new policies:

```
surr_loss = -torch.exp(log_prob - old_log_prob) * advantages
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:224-229]()

### KL Divergence Calculation

The KL divergence between two Gaussian distributions (old policy and new policy) is calculated as:

```
kl = -torch.log(std/std_old) + (std.pow(2) + (mean-mean_old).pow(2))/(2*std_old.pow(2)) - 0.5
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:251-258]()

### Conjugate Gradient Implementation

The conjugate gradient method is used to compute the natural gradient efficiently without explicitly forming the Fisher information matrix:

```
x = conjugate_gradient(fisher_vector_product, -gradient, max_iterations)
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:260-278]()

### Line Search

Line search is used to find the optimal step size that improves the objective while satisfying the trust region constraint:

```
success, new_params = line_search(model, loss_fn, params, full_step, expected_improve)
```

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:281-292]()

## Configuration and Hyperparameters

The TRPO implementation is configured with the following key hyperparameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gamma` | 0.99 | Discount factor for future rewards |
| `nsteps` | 1024 | Number of steps to collect before updating |
| `lr` | 3e-4 | Learning rate for critic updates |
| `batch_size` | 64 | Batch size for critic updates |
| `vf_itrs` | 5 | Number of value function update iterations |
| `tau` | 0.95 | GAE parameter for advantage estimation |
| `damping` | 0.1 | Damping coefficient for numerical stability |
| `max_kl` | 0.01 | Maximum KL divergence for trust region |

Sources: [TrustRegionPolicyOptimization(TRPO)/arguments.py:1-17]()

## Usage Example

To use the TRPO implementation:

```python
# Initialize hyperparameters
args = arguments.ARGS()
# Create environment
env = gym.make(args.env_name)
# Initialize TRPO agent
trpo_trainer = model.trpo_agent(env, args)
# Start learning
trpo_trainer.learn()
```

Sources: [TrustRegionPolicyOptimization(TRPO)/main.py:1-10]()

## Limitations and Considerations

While TRPO provides more stable learning than vanilla policy gradient methods, it has several limitations:

1. Computational complexity - Requires second-order optimization techniques
2. Implementation complexity - More challenging to implement correctly
3. Memory usage - Stores additional copies of the neural network

The author of the codebase notes that "除非脑子烧了或者要学习这个算法，不要使用这个玩意，去用 PPO" (translation: "Unless your brain is fried or you specifically need to learn this algorithm, don't use this thing, go use PPO"). This sentiment reflects the common preference for PPO over TRPO in practical applications due to PPO's simpler implementation and comparable performance.

Sources: [TrustRegionPolicyOptimization(TRPO)/readme.md:3-4]()

## Observation Normalization

The implementation uses a running normalization filter for state observations, which helps stabilize training:

```
obs = running_state(obs)
```

This normalization transforms observations to have zero mean and unit variance based on the running statistics.

Sources: [TrustRegionPolicyOptimization(TRPO)/model.py:94-122](), [TrustRegionPolicyOptimization(TRPO)/running_filter.py:47-72]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ProximalPolicyOptimization(PPO)/LunarLander.png](ProximalPolicyOptimization(PPO)/LunarLander.png)
- [ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png](ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml](ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py](ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py](ProximalPolicyOptimization(PPO)/PPOGitHub/model.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py](ProximalPolicyOptimization(PPO)/PPOGitHub/test.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py](ProximalPolicyOptimization(PPO)/PPOGitHub/train.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py](ProximalPolicyOptimization(PPO)/PPOMedium/model.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py](ProximalPolicyOptimization(PPO)/PPOMedium/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py](ProximalPolicyOptimization(PPO)/PPOMedium/train.py)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Proximal Policy Optimization (PPO) is an on-policy reinforcement learning algorithm that improves upon previous policy gradient methods by using a clipped surrogate objective function. This page explains the PPO implementation in the codebase, including its architecture, key components, and algorithmic details. For information about distributed PPO implementation, see [Distributed PPO (DPPO)](#3.4).

## Overview

PPO addresses a fundamental challenge in policy gradient methods: determining the optimal step size for policy updates. If the step size is too large, the policy may change drastically, leading to performance collapse. Too small, and learning becomes inefficient.

PPO solves this by:
1. Using a surrogate objective function that limits the policy change
2. Clipping the probability ratio to prevent extreme policy updates
3. Combining policy optimization with value function estimation

The repository implements two versions of PPO:

```mermaid
flowchart TD
    subgraph "PPO Implementations"
        PPO["PPO Algorithm"]
        PPO --> PPOMedium["Medium Implementation<br>Continuous Actions"]
        PPO --> PPOGitHub["GitHub Implementation<br>Discrete Actions"]
    end
```

Sources: [ProximalPolicyOptimization(PPO)/readme.md:4-6]()

## Algorithm Fundamentals

PPO employs a clipped surrogate objective function that constrains policy updates to prevent performance collapse. This is a simplified version of Trust Region Policy Optimization (TRPO) that is easier to implement and tune.

### Key Concepts

```mermaid
flowchart TD
    subgraph "PPO Components"
        direction LR
        A["Actor Network"] -->|"Outputs Action<br>Probabilities"| P["Policy π(a|s;θ)"]
        C["Critic Network"] -->|"Estimates"| V["Value Function V(s)"]
        P --> R["Probability Ratio<br>r(θ) = π(a|s;θ)/π(a|s;θold)"]
        V --> ADV["Advantage Estimation<br>A(s,a)"]
        R --> CLIP["Clipped Surrogate<br>Objective"]
        ADV --> CLIP
        CLIP --> LOSS["PPO Loss Function"]
    end
```

The core PPO algorithm follows these steps:
1. Collect trajectory data using the current policy
2. Compute advantage estimates for each state-action pair
3. Optimize the clipped surrogate objective
4. Update the value function

The clipped surrogate objective is defined as:

```
L(θ) = min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t)
```

Where:
- r_t(θ) is the probability ratio between new and old policy
- A_t is the advantage estimate
- ε is the clip parameter (typically 0.2)

Sources: [ProximalPolicyOptimization(PPO)/readme.md:31-35](), [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:77-96]()

## PPO Implementation Architecture

The repository contains two implementations of PPO:

### Medium Implementation (Continuous Action Space)

The Medium implementation supports continuous action spaces and is used for environments like Pendulum-v1.

```mermaid
classDiagram
    class PPO {
        +actor: FeedForwardNN
        +critic: FeedForwardNN
        +conv_mat: covariance matrix
        +learn(total_timesteps)
        +rollout()
        +get_action(obs)
        +compute_rewardtogo(batch_rewards)
        +evaluate(obs, acts)
        +save_model(dir)
    }

    class FeedForwardNN {
        +forward(observation)
    }

    PPO --> FeedForwardNN : "uses for\nactor and critic"
```

This implementation:
- Uses feedforward neural networks for both actor and critic
- Handles continuous action spaces with a multivariate normal distribution
- Updates networks using the PPO clipped objective
- Computes returns using discounted rewards

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:13-198]()

### GitHub Implementation (Discrete Action Space)

The GitHub implementation supports discrete action spaces and includes additional features like General Advantage Estimation and entropy bonus.

```mermaid
classDiagram
    class PPOClip {
        +actor: Actor
        +critic: Critic
        +old_actor: Actor
        +old_critic: Critic
        +buffer: dict
        +update()
        +learn(env)
        +test(env)
        +store_transition()
        +finish_path(last_val)
        +get_data()
        +evaluate(state, action)
    }

    class Actor {
        +forward(x)
        +act(x)
        +act_all_probs(x)
    }

    class Critic {
        +forward(x)
    }

    PPOClip --> Actor
    PPOClip --> Critic
    PPOClip --> "old_actor" Actor
    PPOClip --> "old_critic" Critic
```

This implementation:
- Separates actor and critic into distinct classes
- Maintains "old" networks for computing probability ratios
- Uses a buffer system to store and manage transitions
- Implements General Advantage Estimation (GAE)
- Supports mini-batch training
- Includes entropy bonus for exploration

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:13-271]()

## Implementation Details

### Actor-Critic Architecture

Both implementations use an actor-critic architecture where:
- The actor (policy network) determines which actions to take
- The critic (value network) evaluates the state value to help compute advantages

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        State["Environment State"] --> Actor["Actor Network π(a|s;θ)"]
        State --> Critic["Critic Network V(s;φ)"]
        Actor --> Action["Action Selection"]
        Action --> Environment["Environment"]
        Environment --> Reward["Reward r"]
        Environment --> "Next State s'"
        Reward --> Advantage["Advantage Computation<br>A(s,a) = Q(s,a) - V(s)"]
        Critic --> Advantage
        Advantage --> ActorUpdate["Actor Network Update"]
        Reward --> CriticTarget["Critic Target<br>(Discounted Returns)"]
        CriticTarget --> CriticUpdate["Critic Network Update"]
    end
```

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:33-48](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:113-120]()

### Data Collection and Trajectory Management

A key aspect of PPO is on-policy data collection:

1. **Medium Implementation**:
   - Collects trajectories using the `rollout()` method
   - Computes rewards-to-go with discounting
   - Uses entire batches for updates

2. **GitHub Implementation**:
   - Uses a structured buffer to store transitions
   - Implements General Advantage Estimation (GAE)
   - Supports mini-batching for more efficient training
   - Normalizes advantages for stable learning

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:109-147](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:136-202]()

### Advantage Estimation

Both implementations compute advantages, but with different approaches:

1. **Medium Implementation**:
   - Computes advantages as the difference between returns and critic values
   - Normalizes advantages for stability

2. **GitHub Implementation**:
   - Uses Generalized Advantage Estimation (GAE)
   - Combines one-step TD errors with exponential weighting
   - Provides a better bias-variance tradeoff

The GAE formula used is:

```
Â_t = δ_t + (γλ)δ_{t+1} + ... + (γλ)^{T-t-1}δ_{T-1}
```

Where:
- δ_t is the TD error: r_t + γV(s_{t+1}) - V(s_t)
- γ is the discount factor
- λ is the GAE parameter

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:169-181](), [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:70-74]()

### Policy Update Mechanism

The core of PPO is the policy update mechanism, which uses the clipped surrogate objective:

```mermaid
flowchart LR
    subgraph "PPO Policy Update"
        direction TB
        OldPolicy["Old Policy π_old(a|s)"] --> Ratio["Probability Ratio<br>r(θ) = π(a|s)/π_old(a|s)"]
        NewPolicy["New Policy π(a|s)"] --> Ratio
        Ratio --> Surrogate1["Surrogate1<br>r(θ)·A(s,a)"]
        Ratio --> ClippedRatio["Clipped Ratio<br>clip(r(θ), 1-ε, 1+ε)"]
        ClippedRatio --> Surrogate2["Surrogate2<br>clip(r(θ), 1-ε, 1+ε)·A(s,a)"]
        Surrogate1 --> Min["min(Surrogate1, Surrogate2)"]
        Surrogate2 --> Min
        Min --> Loss["PPO Loss<br>L = -E[min(...)]"]
        Loss --> GradientUpdate["Gradient Update"]
    end
```

The implementation details show how the clipped surrogate objective is applied:

1. **Medium Implementation**:
   ```python
   # Calculate ratios between new and old policies
   ratios = t.exp(current_log_probs-batch_log_probs)
   # Calculate surrogate losses
   surr1 = ratios*a_k
   surr2 = t.clamp(ratios, 1-self.clip, 1+self.clip)*a_k
   # Calculate actor loss
   actor_loss = (-t.min(surr1, surr2)).mean()
   ```

2. **GitHub Implementation**:
   - Also adds an entropy bonus to encourage exploration
   - Uses mini-batches for more efficient training
   - Includes a learning rate schedule

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:77-89]()

## Training Process

The training process follows these steps:

```mermaid
flowchart TD
    subgraph "PPO Training Process"
        Init["Initialize Networks"] --> Collect["Collect Trajectories"]
        Collect --> ComputeAdv["Compute Advantages"]
        ComputeAdv --> Update["Update Policy & Value Function"] 
        Update --> Repeat["Repeat Until Convergence"]
        Repeat --> Collect
    end
```

The code implements this process with:

1. **Data Collection**:
   - Execute the current policy in the environment
   - Store state, action, reward, and probability information

2. **Advantage Calculation**:
   - Compute discounted returns
   - Estimate advantages using GAE or TD errors

3. **Policy and Value Function Updates**:
   - Update policy using the clipped surrogate objective
   - Update value function to minimize MSE with returns
   - Potentially include entropy bonus for exploration

4. **Hyperparameter Configuration**:
   - Learning rates for actor and critic
   - Clipping parameter ε (usually 0.2)
   - Discount factor γ
   - Number of epochs per update
   - Batch size (if using mini-batches)

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-107](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:310-355]()

## Example Usage

To use the PPO implementation:

### Medium Implementation (Continuous Actions)

```python
# Create environment
env = gym.make("Pendulum-v1")

# Initialize PPO agent
writer = SummaryWriter("./logs")
ppo = model.PPO(env, writer)

# Train the agent
ppo.learn(1500000)

# Save the trained model
ppo.save_model("./saved_models")
```

### GitHub Implementation (Discrete Actions)

```python
# Load configuration
with open("config.yaml", 'r') as stream:
    config = yaml.load(stream, Loader=yaml.FullLoader)

# Create environment
env = make_env('LunarLander-v2')

# Initialize PPO agent
algo = PPOClip(config)

# Train the agent
algo.learn(env)
```

The configuration file (`config.yaml`) contains hyperparameters like learning rates, clip parameter, and network sizes.

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:1-9](), [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16]()

## Performance Characteristics

PPO demonstrates good performance on a variety of environments:

- **LunarLander-v2**: Discrete action space environment
- **LunarLanderContinuous-v2**: Continuous action space environment
- **BipedalWalker-v3**: Complex continuous control task

However, the repository notes that PPO can sometimes get stuck in local optima, especially in environments with sparse rewards.

### Advantage over Other Methods

PPO offers several advantages over other policy gradient methods:

1. **Simplicity**: Easier to implement than TRPO while maintaining similar performance
2. **Stability**: Clipped objective prevents destructive policy updates
3. **Sample Efficiency**: Often requires fewer samples than older methods
4. **Hyperparameter Robustness**: Works well across environments with minimal tuning

Sources: [ProximalPolicyOptimization(PPO)/readme.md:18-45]()

## Limitations and Considerations

While PPO is effective for many problems, there are some limitations to consider:

1. **Local Optima**: May get stuck in suboptimal solutions for environments with sparse rewards
2. **On-Policy Learning**: Cannot efficiently reuse past experience data
3. **Hyperparameter Sensitivity**: Performance can depend on proper tuning
4. **Sample Efficiency**: Still less sample-efficient than some off-policy methods like SAC

The readme notes this limitation specifically:
> "PPO has a fatal flaw, which is that it can easily fall into a local minimum"

Sources: [ProximalPolicyOptimization(PPO)/readme.md:3-4]()

## Related Algorithms

PPO is related to several other reinforcement learning algorithms in the repository:

- **[Trust Region Policy Optimization (TRPO)](#3.2)**: PPO is a simplified version of TRPO
- **[Policy Gradient (PG)](#3.1)**: PPO builds upon basic policy gradient methods
- **[Actor-Critic (AC)](#4.1)**: PPO uses an actor-critic architecture
- **[Distributed PPO (DPPO)](#3.4)**: A distributed version of PPO for parallel training

Sources: [ProximalPolicyOptimization(PPO)/readme.md:46-50]()

## Summary

Proximal Policy Optimization (PPO) is a robust policy gradient method that balances simplicity and performance. By using a clipped surrogate objective, PPO prevents destructive policy updates while maintaining good sample efficiency. The implementation in this repository provides both discrete and continuous action space versions, with features like advantage estimation, entropy bonuses, and mini-batch training.

---

# Page: Distributed PPO (DPPO)

# Distributed PPO (DPPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py](ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py](ProximalPolicyOptimization(PPO)/PPOGitHub/model.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py](ProximalPolicyOptimization(PPO)/PPOGitHub/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py](ProximalPolicyOptimization(PPO)/PPOMedium/model.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py](ProximalPolicyOptimization(PPO)/PPOMedium/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py](ProximalPolicyOptimization(PPO)/PPOMedium/train.py)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



This document describes the Distributed Proximal Policy Optimization (DPPO) algorithm implementation in the reinforcement learning repository. DPPO extends the standard PPO algorithm (described in [Proximal Policy Optimization (PPO)](#3.3)) to a distributed computing architecture, enabling parallel training across multiple workers for improved sample efficiency and faster convergence.

## 1. Overview of DPPO

Distributed PPO is a parallelized version of the Proximal Policy Optimization algorithm that distributes the data collection and potentially the policy updates across multiple workers. While preserving PPO's core stability mechanisms like the clipped surrogate objective, DPPO introduces parallelism to accelerate training in complex environments.

```mermaid
flowchart TD
    subgraph "Algorithm Evolution"
        PG["Policy Gradient"]
        TRPO["Trust Region Policy Optimization"]
        PPO["Proximal Policy Optimization"] 
        DPPO["Distributed Proximal Policy Optimization"]
        
        PG --> TRPO
        TRPO --> PPO
        PPO --> DPPO
    end
```

Sources: [readme.md:37-38](), [ProximalPolicyOptimization(PPO)/readme.md:1-4]()

## 2. DPPO Architecture

DPPO utilizes a distributed architecture to collect experiences in parallel, enabling faster training by leveraging multiple CPU cores or machines. The architecture typically follows one of two main patterns: synchronous or asynchronous update mechanisms.

```mermaid
flowchart TD
    subgraph "DPPO Architecture"
        subgraph "Worker Processes" 
            W1["Worker 1"] 
            W2["Worker 2"]
            W3["Worker 3"]
            WN["Worker N"]
        end
        
        CP["Central Parameter Server"]
        
        W1 <--> |"Experiences/Gradients"| CP
        W2 <--> |"Experiences/Gradients"| CP
        W3 <--> |"Experiences/Gradients"| CP
        WN <--> |"Experiences/Gradients"| CP
        
        CP --> |"Updated Policy"| W1 & W2 & W3 & WN
    end
```

Sources: [ProximalPolicyOptimization(PPO)/readme.md:17-24](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:80-96]()

## 3. Implementation Components

The DPPO implementation builds upon the standard PPO components with additional synchronization mechanisms. The core components include:

### 3.1 Actor-Critic Networks

Like standard PPO, DPPO employs an actor-critic architecture:

```mermaid
flowchart LR
    subgraph "Network Architecture"
        Input["State Input"]
        
        subgraph "Actor Network"
            AF1["Hidden Layer"]
            AF2["Hidden Layer"]
            AP["Action Probability/Mean"]
        end
        
        subgraph "Critic Network"
            CF1["Hidden Layer"]
            CF2["Hidden Layer"]
            CV["State Value"]
        end
        
        Input --> AF1
        Input --> CF1
        AF1 --> AF2
        AF2 --> AP
        CF1 --> CF2
        CF2 --> CV
    end
```

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:16-31](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:13-77]()

### 3.2 Worker Processes

Each worker in DPPO:
1. Maintains a local copy of the policy (actor) and value (critic) networks
2. Collects experiences by interacting with its own environment instance
3. Computes advantages and returns locally
4. Either:
   - Sends experiences to a central server (in centralized training)
   - Computes gradients and sends them to be aggregated (in distributed optimization)

### 3.3 Parameter Server

The parameter server:
1. Aggregates experiences or gradients from workers
2. Updates the global policy and value networks
3. Synchronizes the updated networks with all workers

Sources: [ProximalPolicyOptimization(PPO)/readme.md:25-39]()

## 4. Training Process

The DPPO training process combines PPO's update mechanism with distributed data collection:

```mermaid
sequenceDiagram
    participant PS as "Parameter Server"
    participant W1 as "Worker 1"
    participant W2 as "Worker 2"
    participant WN as "Worker N"
    
    Note over PS,WN: Initialization Phase
    PS->>W1: Send initial policy parameters
    PS->>W2: Send initial policy parameters
    PS->>WN: Send initial policy parameters
    
    loop Training Iteration
        Note over W1,WN: Data Collection Phase (Parallel)
        par Workers collect data independently
            W1->>W1: Collect trajectories
            W2->>W2: Collect trajectories
            WN->>WN: Collect trajectories
        end
        
        Note over W1,WN: Computation Phase (Parallel)
        par Workers compute advantages
            W1->>W1: Compute GAE
            W2->>W2: Compute GAE
            WN->>WN: Compute GAE
        end
        
        Note over PS,WN: Synchronization Phase
        W1->>PS: Send experiences/gradients
        W2->>PS: Send experiences/gradients
        WN->>PS: Send experiences/gradients
        
        Note over PS: Update Phase
        PS->>PS: Update policy using PPO objective
        
        PS->>W1: Send updated parameters
        PS->>W2: Send updated parameters
        PS->>WN: Send updated parameters
    end
```

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-106](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:321-376]()

## 5. Key Implementation Details

### 5.1 PPO Clipped Objective

DPPO uses the same clipped surrogate objective as standard PPO to maintain stable updates:

| Component | Formula |
|-----------|---------|
| Probability Ratio | r(θ) = π_θ(a\|s) / π_θ_old(a\|s) |
| Clipped Objective | L^CLIP(θ) = Ê_t[ min(r_t(θ)Â_t, clip(r_t(θ), 1-ε, 1+ε)Â_t) ] |
| Advantage Estimation | Â_t = δ_t + (γλ)δ_{t+1} + ... + (γλ)^{T-t+1}δ_{T-1} |

Where δ_t = r_t + γV(s_{t+1}) - V(s_t) is the TD error.

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:80-85](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:296-303]()

### 5.2 Synchronization Methods

DPPO typically uses one of two synchronization approaches:

1. **Synchronous Updates**: All workers wait until everyone has collected their data before performing a policy update.
   - More stable but potentially slower due to waiting
   - Simpler to implement and debug

2. **Asynchronous Updates**: Workers operate independently, updating the shared policy whenever they complete their data collection.
   - Faster throughput but potentially less stable
   - More complex implementation due to lock management

Sources: [ProximalPolicyOptimization(PPO)/readme.md:30-38]()

### 5.3 Advantage Estimation

Like standard PPO, DPPO uses Generalized Advantage Estimation (GAE) to compute the advantage function:

```python
# Compute advantages using GAE
vals = np.append(values[path_slice], last_val)
rews = np.append(rewards[path_slice], last_val)
deltas = rews[:-1] + gamma*vals[1:] - vals[:-1]
advantages[path_slice] = discount_cumsum(deltas, gamma*lambda)
```

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:169-181]()

## 6. Practical Considerations

### 6.1 When to Use DPPO

DPPO is most beneficial in the following scenarios:

- Training on compute-intensive environments
- When sample efficiency is less of a concern than wall-clock training time
- When multiple CPU cores or machines are available
- For problems requiring extensive exploration

### 6.2 Implementation Challenges

Several challenges need to be addressed in DPPO implementations:

| Challenge | Solution |
|-----------|----------|
| Load Balancing | Ensure workers have similar computational loads |
| Communication Overhead | Minimize data transfer between workers and parameter server |
| Synchronization Barriers | Choose appropriate sync frequency to balance stability and speed |
| Resource Management | Allocate resources efficiently across workers |
| Reproducibility | Set fixed random seeds for all workers |

### 6.3 Comparing to Other Distributed RL Methods

DPPO should be compared to other distributed reinforcement learning methods when selecting an approach:

| Algorithm | Advantages | Disadvantages |
|-----------|------------|--------------|
| DPPO | Stable like PPO, scalable | Communication overhead between workers |
| A3C | No parameter server needed | Less sample efficient than PPO-based methods |
| IMPALA | Very high throughput | More complex implementation |
| APEX | Works with off-policy algorithms | Higher memory requirements |

Sources: [ProximalPolicyOptimization(PPO)/readme.md:30-38]()

## 7. Code Structure

The DPPO implementation builds on the core PPO algorithm with additional components for worker management and synchronization:

```mermaid
classDiagram
    class PPOClip {
        +actor: Actor
        +critic: Critic
        +old_actor: Actor
        +old_critic: Critic
        +buffer: dict
        +update()
        +learn()
        +evaluate()
    }
    
    class Actor {
        +forward()
        +act()
    }
    
    class Critic {
        +forward()
    }
    
    class DPPO {
        +workers: list
        +parameter_server: ParameterServer
        +synchronize()
        +distribute_update()
    }
    
    class Worker {
        +local_actor: Actor
        +local_critic: Critic
        +env: Environment
        +collect_trajectories()
        +compute_advantages()
    }
    
    class ParameterServer {
        +global_actor: Actor
        +global_critic: Critic
        +aggregate_updates()
        +broadcast_parameters()
    }
    
    PPOClip <|-- DPPO
    DPPO *-- Worker
    DPPO *-- ParameterServer
    Worker *-- Actor
    Worker *-- Critic
    ParameterServer *-- Actor
    ParameterServer *-- Critic
```

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:80-394](), [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:34-197]()

## 8. Conclusion

Distributed PPO (DPPO) extends the PPO algorithm to distributed computing environments, allowing for faster training by parallelizing data collection across multiple workers. While maintaining the stability benefits of PPO's clipped objective, DPPO adds synchronization mechanisms to coordinate updates across workers. The implementation balances the trade-offs between communication overhead and training speed, making it suitable for compute-intensive reinforcement learning tasks where wall-clock time matters more than sample efficiency.

When properly configured, DPPO can significantly reduce training time while preserving the sample efficiency and stability characteristics that make PPO popular.

Sources: [readme.md:37-38](), [ProximalPolicyOptimization(PPO)/readme.md:1-69]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md](ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/README.md](ActorCriticwithExperienceReplay(ACER)/acer-github/README.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py](ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py](ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py](ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py)
- [ActorCriticwithExperienceReplay(ACER)/readme.md](ActorCriticwithExperienceReplay(ACER)/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Actor-Critic methods represent a hybrid approach in reinforcement learning that combines elements from both policy-based and value-based methods. This page covers the Actor-Critic methods implemented in the repository, including basic Actor-Critic (AC), Advantage Actor-Critic (A2C), Actor-Critic with Experience Replay (ACER), Deep Deterministic Policy Gradient (DDPG), Twin Delayed DDPG (TD3), and Soft Actor-Critic (SAC). For information about Policy Gradient methods, see [Policy-Based Methods](#3).

## Core Concept of Actor-Critic

Actor-Critic methods feature two main components:
1. An **Actor** that learns the policy function π(a|s) - determining which actions to take
2. A **Critic** that learns the value function (either Q-value or state-value) - evaluating those actions

This dual architecture allows for policy improvement guided by value estimation, combining the advantages of both policy-based and value-based methods.

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        Environment["Environment"]
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nQ(s,a;w) or V(s;w)"]
        
        Environment -- "State s" --> Actor
        Environment -- "State s" --> Critic
        Actor -- "Action a" --> Environment
        Environment -- "Reward r\nNext state s'" --> Critic
        Critic -- "TD Error\nor Advantage" --> Actor
    end
```

Sources: [readme.md:563-570](). 

## Actor-Critic Methods vs Other Approaches

Actor-Critic methods bridge the gap between value-based methods (like DQN) and policy-based methods (like Policy Gradient).

| Approach | Primary Component | Update Method | Action Selection | Continuous Actions |
|----------|-------------------|---------------|------------------|-------------------|
| Value-Based | Value Function | TD Error | ε-greedy or argmax | Challenging |
| Policy-Based | Policy Function | REINFORCE | Stochastic sampling | Natural |
| Actor-Critic | Both Policy and Value | Policy Gradient with Value Baseline | Guided by both | Natural |

The key advantage of Actor-Critic methods is that they can provide lower variance policy updates than pure policy gradient methods while remaining sample-efficient when combined with techniques like experience replay.

Sources: [readme.md:563-570](), [readme.md:30-40]().

## Basic Actor-Critic (AC)

The basic Actor-Critic algorithm uses TD learning to update the critic and policy gradients to update the actor.

```mermaid
flowchart LR
    subgraph "Basic Actor-Critic Learning Process"
        direction LR
        A["Observe state s"] --> B["Select action a\nusing Actor π(a|s;θ)"]
        B --> C["Execute action a\nGet reward r, new state s'"]
        C --> D["Compute TD Error\nδ = r + γV(s';w) - V(s;w)"]
        D --> E["Update Critic\nw ← w + α·δ·∇wV(s;w)"]
        E --> F["Update Actor\nθ ← θ + β·δ·∇θlogπ(a|s;θ)"]
        F --> G["Set s ← s'"]
        G --> |"Loop"| A
    end
```

In this implementation, the critic learns to estimate the value function while the actor updates its policy based on the TD error from the critic. Unlike pure policy gradient methods, AC doesn't need to complete full episodes to update the policy.

Sources: [readme.md:563-570]().

## Advantage Actor-Critic (A2C)

A2C enhances the basic AC algorithm by using the advantage function instead of just the TD error to guide policy updates.

```mermaid
flowchart TD
    subgraph "A2C Components"
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nV(s;w)"]
        Advantage["Advantage Calculator\nA(s,a) = Q(s,a) - V(s)"]
        
        Actor --> |"Policy Loss"| PolicyUpdate["Policy Update"]
        Critic --> |"Value Estimate"| Advantage
        Advantage --> |"Advantage Value"| PolicyUpdate
        Critic --> |"Value Loss"| ValueUpdate["Value Update"]
    end
```

The advantage function A(s,a) = Q(s,a) - V(s) measures how much better taking a specific action is compared to the average action in that state. By using the advantage function, A2C reduces variance in policy updates while maintaining an unbiased policy gradient estimate.

Sources: [readme.md:30-31](), [readme.md:563-564]().

## Actor-Critic with Experience Replay (ACER)

ACER extends Actor-Critic methods to an off-policy setting by incorporating experience replay, allowing for more sample-efficient learning.

```mermaid
flowchart TD
    subgraph "ACER Architecture"
        Actor["Actor Network\nπ(a|s;θ)"]
        Critic["Critic Network\nQ(s,a;w)"]
        ExpReplay["Experience Replay Buffer"]
        ImSampling["Importance Sampling\nρ = π(a|s)/μ(a|s)"]
        TruncImRatio["Truncated Importance Ratio\nmin(c, ρ)"]
        RetraceLoss["Retrace Q-value Estimation"]
        TrustRegion["Trust Region Update"]
        
        Environment --> |"Experiences\n(s,a,r,s')"| ExpReplay
        ExpReplay --> |"Batch Samples"| ImSampling
        ImSampling --> TruncImRatio
        TruncImRatio --> RetraceLoss
        RetraceLoss --> |"Q-value Targets"| Critic
        Critic --> |"Action-values"| Actor
        Actor --> |"Policy Update"| TrustRegion
        TrustRegion --> Actor
    end
```

ACER introduces several important techniques:
1. **Truncated importance sampling** to handle off-policy learning with less variance
2. **Retrace Q-value estimation** for more efficient learning 
3. **Efficient trust region policy optimization** to control policy updates

The code structure in ACER includes:
- **ActorCritic** base class with parameter/gradient copying functionality
- **DiscreteActorCritic** and **ContinuousActorCritic** implementations for different action spaces
- **Brain** class that centralizes these networks
- **ReplayBuffer** for storing and sampling transitions

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:1-26](), [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:8-182](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]().

## Deep Deterministic Policy Gradient (DDPG)

DDPG is an Actor-Critic algorithm specifically designed for continuous action spaces, combining ideas from DQN and deterministic policy gradients.

```mermaid
flowchart LR
    subgraph "DDPG Architecture"
        direction LR
        State["State s"] --> Actor["Actor μ(s;θ)"]
        State --> Critic["Critic Q(s,a;w)"]
        Actor --> |"Action a"| Critic
        Critic --> |"∇aQ(s,a;w)|a=μ(s;θ)"| ActorGrad["∇θμ(s;θ)·∇aQ(s,a;w)|a=μ(s;θ)"]
        ActorGrad --> ActorUpdate["Actor Update"]
        
        TargetActor["Target Actor μ'(s;θ')"]
        TargetCritic["Target Critic Q'(s,a;w')"]
        State --> |"Next State s'"| TargetActor
        TargetActor --> |"Next Action a'"| TargetCritic
        TargetCritic --> |"y = r + γQ'(s',a';w')"| CriticTarget["Critic Target"]
        CriticTarget --> |"(y - Q(s,a;w))²"| CriticUpdate["Critic Update"]
        
        SoftUpdate1["Soft Update\nθ' ← τθ' + (1-τ)θ"]
        SoftUpdate2["Soft Update\nw' ← τw' + (1-τ)w"]
        ActorUpdate --> SoftUpdate1 --> TargetActor
        CriticUpdate --> SoftUpdate2 --> TargetCritic
    end
```

Key features of DDPG:
1. **Deterministic policy** that directly outputs the action: a = μ(s;θ)
2. **Experience replay** for sample efficiency
3. **Target networks** for stability in learning
4. **Soft updates** to slowly track the learned networks
5. **Exploration noise** (often Ornstein-Uhlenbeck process) added to the deterministic policy during training

Sources: [readme.md:34](), [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py:4-27]().

## Twin Delayed DDPG (TD3)

TD3 addresses several issues with DDPG, particularly the overestimation bias in Q-value estimation.

```mermaid
flowchart LR
    subgraph "TD3 Architecture"
        direction LR
        
        Actor["Actor μ(s;θ)"]
        Critic1["Critic 1 Q1(s,a;w1)"]
        Critic2["Critic 2 Q2(s,a;w2)"]
        
        TargetActor["Target Actor μ'(s;θ')"]
        TargetCritic1["Target Critic 1 Q1'(s,a;w1')"]
        TargetCritic2["Target Critic 2 Q2'(s,a;w2')"]
        
        State --> Actor
        State --> Critic1
        State --> Critic2
        Actor --> |"Action a"| Critic1
        Actor --> |"Action a"| Critic2
        
        NextState["Next State s'"] --> TargetActor
        TargetActor --> |"Next Action a'\n+ Noise"| TargetCritic1
        TargetActor --> |"Next Action a'\n+ Noise"| TargetCritic2
        
        TargetCritic1 --> Min["min(Q1',Q2')"]
        TargetCritic2 --> Min
        Min --> |"y = r + γ·min(Q1',Q2')"| Target["Target Q-value"]
        
        Target --> |"Update Critic 1"| Critic1
        Target --> |"Update Critic 2"| Critic2
        
        DelayedUpdate["Delayed Policy Update\n(Every d steps)"]
        Critic1 --> |"Policy Gradient"| DelayedUpdate
        DelayedUpdate --> Actor
        
        SoftUpdate["Soft Target Updates"]
        Actor --> SoftUpdate --> TargetActor
        Critic1 --> SoftUpdate --> TargetCritic1
        Critic2 --> SoftUpdate --> TargetCritic2
    end
```

TD3 introduces three key innovations:
1. **Twin critics** to reduce overestimation bias by taking the minimum Q-value
2. **Delayed policy updates** to reduce variance by updating the policy less frequently than the critics
3. **Target policy smoothing** by adding noise to the target actions

Optional components include Prioritized Experience Replay (PER) and Hindsight Experience Replay (HER) for improved performance in specific scenarios.

Sources: [readme.md:35]().

## Soft Actor-Critic (SAC)

SAC is an off-policy Actor-Critic algorithm that maximizes both expected return and entropy, encouraging exploration while optimizing performance.

```mermaid
flowchart TD
    subgraph "SAC Architecture"
        State["State s"] --> PolicyNetwork["Policy Network\nπ(a|s;φ)"]
        State --> QNetwork1["Q-Network 1\nQ1(s,a;θ1)"]
        State --> QNetwork2["Q-Network 2\nQ2(s,a;θ2)"]
        State --> ValueNetwork["Value Network\nV(s;ψ)"]
        
        PolicyNetwork --> |"Sample action a"| QNetwork1
        PolicyNetwork --> |"Sample action a"| QNetwork2
        
        QNetwork1 --> MinQ["min(Q1,Q2)"]
        QNetwork2 --> MinQ
        
        PolicyNetwork --> |"Entropy\nH(π(·|s))"| EntropyTerm["α·H(π(·|s))"]
        MinQ --> |"Q-value"| AdvantageCalc["A(s,a) = Q(s,a) - V(s)"]
        ValueNetwork --> |"Baseline"| AdvantageCalc
        
        EntropyTerm --> PolicyLoss["Policy Loss"]
        AdvantageCalc --> PolicyLoss
        
        PolicyLoss --> UpdatePolicy["Update Policy"]
        
        TargetValueNetwork["Target Value Network\nV'(s;ψ')"]
        MinQ --> |"Soft Value\nV(s) = Ea~π[Q(s,a) - αlogπ(a|s)]"| UpdateValue["Update Value Network"]
        EntropyTerm --> UpdateValue
        UpdateValue --> |"Soft Update"| TargetValueNetwork
        
        NextState["Next State s'"] --> TargetValueNetwork
        TargetValueNetwork --> |"y = r + γV'(s')"| QTargets["Q-Network Targets"]
        QTargets --> UpdateQ["Update Q-Networks"]
    end
```

Key features of SAC:
1. **Maximum entropy** framework that balances exploitation and exploration
2. **Twin Q-networks** to mitigate overestimation bias (similar to TD3)
3. **Automatic temperature adjustment** for the entropy term
4. **Reparameterization trick** for efficient gradient computation
5. **Optional PER** for prioritized sampling from the replay buffer

Sources: [readme.md:33]().

## Code Structure of Actor-Critic Implementations

The repository implements Actor-Critic methods with a modular architecture that separates the actor and critic components while allowing them to interact.

```mermaid
classDiagram
    class ActorCritic {
        +forward(states)
        +copy_parameters_from(source, decay)
        +copy_gradients_from(source)
    }
    
    class DiscreteActorCritic {
        -input_layer
        -hidden_layer
        -action_layer
        -action_value_layer
        +forward(states)
    }
    
    class ContinuousActorCritic {
        -policy_input_layer
        -policy_hidden_layer
        -policy_mean_layer
        -policy_logsd
        -value_layer
        -sdn_state_input_layer
        -sdn_action_input_layer
        -sdn_hidden_layer
        -sdn_advantage_layer
        +forward(states, actions)
        -sdn_forward(states, actions)
    }
    
    class Brain {
        +actor_critic
        +average_actor_critic
    }
    
    class ReplayBuffer {
        -episodes
        +add(transition)
        +sample(batch_size, window_length)
        +extend(transition)
    }
    
    ActorCritic <|-- DiscreteActorCritic
    ActorCritic <|-- ContinuousActorCritic
    Brain *-- ActorCritic
    Brain --> ReplayBuffer
```

The Actor-Critic implementations follow these general principles:
1. Base `ActorCritic` class defines common functionality
2. Specialized implementations for discrete and continuous action spaces
3. Centralized `Brain` class to manage the networks
4. Experience replay functionality through the `ReplayBuffer` class
5. On-policy algorithms (AC, A2C) don't use replay buffers
6. Off-policy algorithms (ACER, DDPG, TD3, SAC) leverage experience replay

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:8-182](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]().

## Actor-Critic Variants: Key Differences

The various Actor-Critic methods in the repository differ in several key aspects:

| Algorithm | Policy Type | Action Space | Off-policy | Key Features |
|-----------|-------------|--------------|------------|--------------|
| AC/A2C | Stochastic | Discrete/Continuous | No | Basic advantage actor-critic |
| ACER | Stochastic | Discrete/Continuous | Yes | Truncated importance sampling, Retrace Q-estimation |
| DDPG | Deterministic | Continuous | Yes | Target networks, exploration noise |
| TD3 | Deterministic | Continuous | Yes | Twin critics, delayed policy updates, target policy smoothing |
| SAC | Stochastic | Continuous | Yes | Maximum entropy, twin critics, temperature tuning |

These variations allow the algorithms to be applied to different types of problems, with trade-offs in terms of sample efficiency, stability, and exploration capabilities.

Sources: [readme.md:30-35](), [ActorCriticwithExperienceReplay(ACER)/readme.md:1-26]().

## Actor-Critic Methods Across Learning Tasks

Actor-Critic methods offer unique benefits for different types of reinforcement learning tasks:

- **Tasks with discrete action spaces**: A2C and ACER work well, with ACER providing better sample efficiency through experience replay
- **Tasks with continuous action spaces**: DDPG, TD3, and SAC excel, with SAC generally offering better exploration through its entropy maximization
- **Tasks requiring exploration**: SAC's entropy maximization framework provides natural exploration
- **Sample-limited scenarios**: Off-policy methods (ACER, DDPG, TD3, SAC) allow reuse of experience through replay buffers
- **Unstable problems**: TD3 and SAC's twin critic approach helps mitigate instability from overestimation bias

The repository provides implementations for all these variants, allowing users to select the most appropriate algorithm for their specific tasks.

Sources: [readme.md:30-35](), [ActorCriticwithExperienceReplay(ACER)/readme.md:43-48]().

---

# Page: Actor-Critic (AC)

# Actor-Critic (AC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Actor-Critic (AC) is a fundamental reinforcement learning algorithm that combines value-based and policy-based methods. This page documents the basic Actor-Critic implementation in the ReinforcementLearning repository. For more advanced Actor-Critic variants like A2C, see [Advantage Actor-Critic (A2C)](#4.2), for ACER see [Actor-Critic with Experience Replay](#4.2), and for DDPG see [Deep Deterministic Policy Gradient](#4.3).

## Overview

Actor-Critic methods bridge the gap between value-based methods (like [Q-Learning](#2.1) and [DQN](#2.2)) and policy-based methods (like [Policy Gradient](#3.1)). The algorithm uses two components:

1. **Actor**: Learns the policy function π(a|s) - determining which actions to take
2. **Critic**: Learns the value function (typically Q or V) - evaluating how good those actions are

This dual architecture helps reduce variance in policy updates while maintaining the ability to learn stochastic policies, making AC methods particularly effective for many reinforcement learning problems.

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        E["Environment"]
        A["Actor Network π(a|s;θ)"]
        C["Critic Network V(s;w)"]
        
        E --"State s"--> A
        E --"State s"--> C
        A --"Action a"--> E
        E --"Reward r, Next state s'"--> C
        C --"TD Error/Advantage"--> A
    end
```

Sources: [readme.md:63-64, 563-570]

## Theory and Concepts

Actor-Critic methods are built on the concept of using an advantage function to guide policy updates, which helps reduce variance in the learning process.

### Key Components

- **State-Value Function**: V(s) - Represents how good a state is
- **Action-Value Function**: Q(s,a) - Represents how good a state-action pair is
- **Advantage Function**: A(s,a) = Q(s,a) - V(s) - Represents how much better taking action a is compared to the average action in state s

The advantage function serves as a baseline that reduces variance in policy gradient updates.

### Policy Gradient with Baseline

For the Actor update, AC uses a variant of the policy gradient theorem with the Critic providing a baseline:

```
∇θ J(θ) = Eπ[∇θ log π(a|s;θ) · A(s,a)]
```

Where A(s,a) is the advantage function that can be approximated using TD error from the Critic.

Sources: [readme.md:572-594, 754-764]

## Implementation Details

In the Actor-Critic implementation, two neural networks work together:

```mermaid
flowchart LR
    subgraph "Actor-Critic Networks"
        S["State Input s"]
        
        subgraph "Actor Network"
            PF["Policy Function"]
            PO["Policy Output π(a|s;θ)"]
        end
        
        subgraph "Critic Network"
            VF["Value Function"]
            VO["Value Output V(s;w)"]
        end
        
        S --> PF
        S --> VF
        PF --> PO
        VF --> VO
        
        TD["TD Error = r + γV(s') - V(s)"]
        
        VO --> TD
        TD --> PF
    end
```

Sources: [readme.md:767-786]

### Training Process

The Actor-Critic training process follows these steps:

1. Observe current state s
2. Select action a using the Actor (policy network)
3. Execute action a, observe reward r and next state s'
4. Calculate TD error using the Critic: δ = r + γV(s') - V(s)
5. Update Critic network to minimize δ²
6. Update Actor network using policy gradient with δ as the advantage estimate
7. Repeat until convergence

This on-policy learning approach continuously improves both policy and value estimation in tandem.

### Advantage Estimation

The simplest form of advantage estimation in AC uses the TD error as an unbiased estimate of the advantage function:

A(s,a) ≈ δ = r + γV(s') - V(s)

This works because the expected value of the TD error is equivalent to the advantage.

Sources: [readme.md:715-722, 774-786]

## Comparison with Other Methods

Actor-Critic sits at the intersection of value-based and policy-based methods:

| Method | Learning Target | Update Type | Sample Efficiency | Stability |
|--------|----------------|-------------|-------------------|-----------|
| Q-Learning/DQN | Q-values | Off-policy | Medium | Medium |
| Policy Gradient | Policy π | On-policy | Low | Low |
| Actor-Critic | Policy π and value V | On-policy | Medium | Higher than PG |
| A2C/A3C | Policy π and value V | On-policy | Medium-High | High |

The Actor-Critic approach provides several advantages:

1. **Lower variance** than pure policy gradient methods
2. **More stable** learning due to the value function baseline
3. **Applicable to continuous action spaces** unlike basic Q-learning
4. **Online updating** unlike Monte Carlo policy gradient methods which require complete episodes

Sources: [readme.md:563-570, 712-741]

## Algorithmic Details

### REINFORCE with Baseline as Actor-Critic

The Actor-Critic algorithm can be viewed as an extension of REINFORCE with a learned baseline. The main difference is that AC uses TD learning for the Critic rather than Monte Carlo returns.

```mermaid
flowchart TD
    subgraph "Actor-Critic Algorithm"
        Init["Initialize Actor π(θ) and Critic V(w)"]
        Observe["Observe state s"]
        SelectA["Select action a ~ π(a|s;θ)"]
        Execute["Execute a, observe r, s'"]
        TDerror["Calculate TD error: δ = r + γV(s';w) - V(s;w)"]
        UpdateC["Update Critic: w ← w + αc·δ·∇wV(s;w)"]
        UpdateA["Update Actor: θ ← θ + αa·δ·∇θlog(π(a|s;θ))"]
        Next["s ← s'"]
        
        Init --> Observe
        Observe --> SelectA
        SelectA --> Execute
        Execute --> TDerror
        TDerror --> UpdateC
        TDerror --> UpdateA
        UpdateA --> Next
        Next -->|"Loop"| Observe
    end
```

Sources: [readme.md:753-770, 774-786]

### On-policy Nature

Actor-Critic is typically implemented as an on-policy algorithm, meaning:

1. The Actor collects experiences by interacting with the environment
2. These same experiences are used to update both Actor and Critic
3. After policy updates, new experiences must be collected using the updated policy

This differs from off-policy methods like DQN, which can learn from experiences collected by older or different policies.

Sources: [readme.md:254-266, 563-570]

## Advantages and Limitations

### Advantages

- Combines the benefits of both value-based and policy-based methods
- Reduces variance in policy gradient updates
- Can handle continuous action spaces
- More sample-efficient than pure policy gradient methods
- Provides online updates without waiting for episode completion

### Limitations

- More complex to implement than pure policy-based or value-based methods
- Still subject to high variance in complex environments
- Sensitive to hyperparameter settings
- As an on-policy method, cannot efficiently reuse past experiences

## Extensions

The Actor-Critic architecture serves as the foundation for numerous advanced algorithms:

1. **A2C/A3C**: Advantage Actor-Critic with synchronous/asynchronous variants
2. **ACER**: Actor-Critic with Experience Replay (off-policy extension)
3. **DDPG**: Deep Deterministic Policy Gradient for continuous action spaces
4. **TD3**: Twin Delayed DDPG with improvements for stability
5. **SAC**: Soft Actor-Critic with entropy maximization

These methods build upon the basic AC framework by addressing various limitations and extending its capabilities.

Sources: [readme.md:30-38]

## Implementation Considerations

When implementing Actor-Critic, several design choices significantly impact performance:

1. **Network architecture**: Separate networks vs. shared feature layers
2. **Advantage estimation**: Simple TD error vs. GAE (Generalized Advantage Estimation)
3. **Update frequency**: Every step vs. n-step returns
4. **Exploration strategy**: Entropy bonus vs. epsilon-greedy

The repository implementation focuses on a straightforward Actor-Critic approach with separate Actor and Critic networks, using TD error for advantage estimation.

Sources: [readme.md:745-786]

## Conclusion

Actor-Critic methods represent a fundamental advancement in reinforcement learning by combining value estimation with direct policy optimization. This hybrid approach addresses limitations of both pure value-based and pure policy-based methods, providing a foundation for many modern RL algorithms. The implementation in this repository demonstrates the core AC approach, which serves as a building block for more sophisticated methods documented in subsequent pages.

---

# Page: Actor-Critic with Experience Replay (ACER)

# Actor-Critic with Experience Replay (ACER)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md](ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/README.md](ActorCriticwithExperienceReplay(ACER)/acer-github/README.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py](ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py](ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py](ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py)
- [ActorCriticwithExperienceReplay(ACER)/readme.md](ActorCriticwithExperienceReplay(ACER)/readme.md)

</details>



## Purpose and Scope

This document details the Actor-Critic with Experience Replay (ACER) algorithm implemented in the repository. ACER extends traditional Actor-Critic methods to off-policy learning, enabling the use of experience replay to improve sample efficiency. This page covers both the theoretical underpinnings and practical implementation of ACER, highlighting key techniques that make off-policy actor-critic learning stable and efficient.

For basic information about Actor-Critic methods, see [Actor-Critic (AC)](#4.1). For other off-policy algorithms for continuous control, see [Deep Deterministic Policy Gradient (DDPG)](#4.3) and [Soft Actor-Critic (SAC)](#4.5).

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:1-5]()

## Key Challenges and Solutions

### The Off-Policy Challenge

Traditional Actor-Critic and policy gradient methods are on-policy, meaning they require data collected from the current policy. This creates several challenges when trying to use experience replay:

1. **Outdated Gradient Estimates**: Policy gradient methods estimate the gradient of the current policy. Using samples from old policies no longer represents the current policy gradient.

2. **State-Action Correlation**: Actor-Critic methods learn policy values that depend on the next state samplings, creating dependencies across multiple timesteps.

To convert Actor-Critic methods to off-policy learning, ACER employs importance sampling, which adjusts the weight of old data to reflect what would have been collected under the current policy.

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:6-14]()

### Importance Sampling with Bias Correction

A key innovation in ACER is the bias-corrected truncation of importance weights. Importance ratios (ρ = π(a|s)/μ(a|s)) can become extremely large or zero, causing instability. ACER addresses this with a truncation technique that maintains the overall expectation while limiting extreme values:

```mermaid
flowchart LR
    subgraph "Importance Weight Truncation with Bias Correction"
        A["Compute ρt = π(at|xt)/μ(at|xt)"] --> B["Apply truncation: min(c, ρt)"]
        B --> C["Add bias correction term"]
        C --> D["Use in policy gradient update"]
    end
```

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:33-37]()

## ACER Architecture

The ACER implementation includes components for both discrete and continuous action spaces:

```mermaid
classDiagram
    class Brain {
        +actor_critic
        +average_actor_critic
    }
    
    class ActorCritic {
        +forward()
        +copy_parameters_from()
        +copy_gradients_from()
    }
    
    class DiscreteActorCritic {
        +input_layer
        +hidden_layer
        +action_layer
        +action_value_layer
        +forward()
    }
    
    class ContinuousActorCritic {
        +policy_input_layer
        +policy_hidden_layer
        +policy_mean_layer
        +policy_logsd
        +value_layer
        +sdn components
        +forward()
        +sdn_forward()
    }
    
    class ReplayBuffer {
        +episodes
        +add()
        +sample()
        +extend()
    }
    
    ActorCritic <|-- DiscreteActorCritic
    ActorCritic <|-- ContinuousActorCritic
    Brain o-- ActorCritic
    Brain o-- "average_actor_critic" ActorCritic
```

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:8-181](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]()

### Actor-Critic Network

ACER uses neural networks to predict both action probabilities (actor) and state/action values (critic):

1. **Discrete Action Spaces**:
   - A network with shared early layers
   - Output layers for action probabilities (via softmax) and action values

2. **Continuous Action Spaces**:
   - Policy network that outputs mean actions and log standard deviations
   - Value network for state values
   - Additional network components for state-dependent action values

```mermaid
flowchart TD
    subgraph "DiscreteActorCritic Network"
        input["State Input"] --> hidden1["Hidden Layer (32 units)"]
        hidden1 --> hidden2["Hidden Layer (32 units)"]
        hidden2 --> action_layer["Action Layer"]
        hidden2 --> value_layer["Action-Value Layer"]
        action_layer --> softmax["Softmax"]
        softmax --> prob["Action Probabilities"]
        value_layer --> values["Action Values"]
    end
```

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:48-80]()

### Replay Buffer

The replay buffer stores trajectories of experiences for off-policy learning:

```mermaid
flowchart LR
    subgraph "ReplayBuffer"
        A["Add Transition"] --> B["Store in Episodes"]
        C["Sample Batch"] --> D["Select Random Trajectories"]
        D --> E["Sample Window from Each"]
        E --> F["Align and Batch Transitions"]
    end
```

Key features of the replay buffer:
- Organizes experiences into episodes
- Can sample batches of trajectories
- Handles trajectories of different lengths
- Supports extending trajectories with zero-reward transitions

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]()

### Trust Region Policy Optimization

ACER uses a more efficient trust region method than TRPO. Instead of computing Hessians of the KL divergence, it maintains an "average policy network" whose parameters are updated as a moving average of the main policy:

```mermaid
flowchart LR
    subgraph "Efficient Trust Region Policy Optimization"
        A["Current Policy θ"] --> B["Update Policy"]
        B --> C["New Policy θ'"]
        C --> D["KL Constraint with Average Policy"]
        A --> E["Update Average Policy"]
        E --> F["θ_avg = α·θ_avg + (1-α)·θ"]
        F --> D
    end
```

The average policy network helps constrain updates to stay within a trust region, preventing too rapid or unstable policy changes.

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:39-41]()

## Core Algorithm Components

ACER combines several key techniques:

1. **Retrace Q-value Estimation**: A method for efficient and low-variance off-policy Q-value estimation

2. **Bias-Corrected Truncated Importance Sampling**: Controls the variance of importance sampling while maintaining correctness

3. **Efficient Trust Region Policy Optimization**: Ensures stable policy updates

```mermaid
flowchart TD
    subgraph "ACER Algorithm Flow"
        A["Collect Experience"] --> B["Store in Replay Buffer"]
        C["Sample Trajectories"] --> D["Compute Retrace Q-values"]
        D --> E["Calculate Truncated Importance Weights"]
        E --> F["Compute Policy Gradient"]
        F --> G["Trust Region Update"]
        G --> H["Update Average Policy"]
        B --> C
        H --> A
    end
```

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:18-22](), [ActorCriticwithExperienceReplay(ACER)/readme.md:49-51]()

## Implementation Details

### Discrete vs. Continuous Control

The implementation supports both discrete and continuous action spaces:

1. **Discrete Control**:
   - Simpler network architecture
   - Direct softmax output for action probabilities

2. **Continuous Control**:
   - More complex with policy mean and standard deviation outputs
   - Uses an additional network for computing advantages
   - Optionally employs Ornstein-Uhlenbeck noise for exploration in continuous domains

```mermaid
flowchart LR
    subgraph "Discrete Control"
        A1["State"] --> B1["Actor-Critic Network"] 
        B1 --> C1["Action Probabilities"]
        B1 --> D1["Action Values"]
    end
    
    subgraph "Continuous Control"
        A2["State"] --> B2["Actor-Critic Network"]
        B2 --> C2["Action Mean & Std"]
        B2 --> D2["State Value"]
        A2 --> E2["State-Dependent Network"]
        E2 --> F2["Advantage Function"]
        D2 --> G2["Q-Value"]
        F2 --> G2
    end
```

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py:48-145]()

### Ornstein-Uhlenbeck Process for Exploration

For continuous control problems with sparse rewards, the implementation optionally uses an Ornstein-Uhlenbeck noise process to add temporally correlated noise to actions, enhancing exploration:

```mermaid
flowchart LR
    subgraph "Ornstein-Uhlenbeck Process"
        A["Previous Value"] --> B["Apply Mean Reversion"]
        B --> C["Add Noise"]
        C --> D["New Value"]
        D --> |"Next Step"| A
    end
```

This temporally correlated noise process helps the agent maintain exploration momentum, which is particularly useful in environments where random actions alone are unlikely to discover rewards.

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py:4-27]()

## ACER Pseudo-code

The ACER algorithm follows these high-level steps:

1. Initialize actor-critic network and average policy network
2. For each iteration:
   - Collect experience using current policy
   - Store transitions in replay buffer
   - Sample batch of trajectories from buffer
   - For each timestep in the sampled trajectories:
     - Compute importance weights (truncated with bias correction)
     - Compute Retrace Q-values
     - Compute policy gradients with off-policy corrections
     - Apply trust region update
     - Update average policy network

The repository implementation follows this structure, with additional features for handling different action spaces and exploration strategies.

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:49-51]()

## Comparison with Other Methods

ACER is more complex than some other actor-critic algorithms but offers advantages in sample efficiency:

| Algorithm | Sample Efficiency | Implementation Complexity | Performance |
|-----------|-------------------|---------------------------|-------------|
| PPO       | Moderate          | Lower                     | Strong      |
| TRPO      | Moderate          | Higher                    | Strong      |
| ACER      | Higher            | Higher                    | Slightly better than PPO on Atari benchmarks |

ACER is particularly well-suited for tasks where interaction with the environment is costly and sample efficiency is paramount.

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:43-47]()

## Summary

ACER represents a significant advancement in combining the benefits of actor-critic methods with off-policy learning. By incorporating experience replay through careful handling of importance sampling, retrace Q-value estimation, and trust region updates, ACER achieves greater sample efficiency while maintaining stable learning dynamics. The implementation in this repository supports both discrete and continuous action spaces, making it versatile across different reinforcement learning tasks.

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:30-41]()

---

# Page: Deep Deterministic Policy Gradient (DDPG)

# Deep Deterministic Policy Gradient (DDPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) algorithm implementation in this repository. DDPG is an actor-critic, model-free algorithm designed to handle continuous action spaces. It combines insights from Deep Q-Networks (DQN) with the deterministic policy gradient approach. For information about extensions to DDPG, see [Twin Delayed DDPG (TD3)](#4.4) and [Multi-Agent DDPG (MADDPG)](#5.1).

Sources: [readme.md:1-46]()

## Algorithm Overview

DDPG addresses a key limitation of traditional policy gradient methods by enabling reinforcement learning in continuous action spaces. It employs a deterministic policy (unlike stochastic policies used in methods like Policy Gradient) and utilizes experience replay and target networks similar to DQN.

### Key Components

```mermaid
flowchart TD
    subgraph "DDPG Architecture"
        A["Actor Network"] -->|"Outputs Actions"| C["Critic Network"]
        S["States"] --> A
        S --> C
        C -->|"Gradients"| A
        
        AT["Actor Target Network"] -.->|"Soft Update"| A
        CT["Critic Target Network"] -.->|"Soft Update"| C
        
        ER["Experience Replay Buffer"] --> C
        ER --> CT
    end
```

DDPG consists of four neural networks:
- **Actor Network**: Determines the best action for a given state
- **Critic Network**: Evaluates the action chosen by the actor
- **Target Networks**: Slow-updating copies of both actor and critic to stabilize training

Additionally, DDPG uses:
- **Experience Replay**: Stores and randomly samples transition experiences
- **Exploration Noise**: Adds noise to actions for exploration (typically Ornstein-Uhlenbeck process)

Sources: [readme.md:150-174](), [readme.md:320-395]()

## Network Architecture

### Actor Network

The actor in DDPG is a deterministic policy network that maps states directly to actions:

```mermaid
flowchart LR
    subgraph "Actor Network μ(s|θμ)"
        I["Input Layer
        (State Dimension)"] --> H1["Hidden Layer 1
        (ReLU)"]
        H1 --> H2["Hidden Layer 2
        (ReLU)"]
        H2 --> O["Output Layer
        (tanh)"]
    end
```

The actor outputs actions in the range [-1, 1] due to the tanh activation function, which are then scaled to the actual action range of the environment.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:15-32]()

### Critic Network

The critic evaluates the quality of a state-action pair by estimating the Q-value:

```mermaid
flowchart LR
    subgraph "Critic Network Q(s,a|θQ)"
        S["State Input"] --> FC1["Feature Layer 1"]
        A["Action Input"] --> FC1
        FC1 --> H1["Hidden Layer
        (ReLU)"]
        H1 --> H2["Hidden Layer
        (ReLU)"]
        H2 --> O["Output Layer
        (Q-value)"]
    end
```

The critic takes both the state and action as input and outputs a scalar Q-value.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:35-62]()

## Implementation Details

### Experience Replay Buffer

The experience replay buffer stores transitions (state, action, reward, next state, done) and randomly samples batches for training:

```mermaid
classDiagram
    class ReplayBuffer {
        +states: numpy.ndarray
        +next_states: numpy.ndarray
        +actions: numpy.ndarray
        +rewards: numpy.ndarray
        +dones: numpy.ndarray
        +ptr: int
        +size: int
        +max_size: int
        +store_transition(s, a, r, s_, d)
        +sample_batch()
    }
```

This reduces correlations in the training data and improves learning stability.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py:6-35]()

### Target Networks

Target networks are copies of the actor and critic networks that update slowly using soft updates:

```
θ_target = τ * θ + (1 - τ) * θ_target
```

Where:
- θ_target: Target network parameters
- θ: Main network parameters
- τ: Soft update coefficient (typically small, e.g., 0.001)

This approach stabilizes training by providing a slowly changing target for the Q-value updates.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:127-134]()

## Training Procedure

The DDPG training procedure follows these steps:

```mermaid
flowchart TD
    I["Initialize Actor, Critic, and Target Networks"] --> R["Reset Environment"]
    R --> A["Select Action with Noise for Exploration"]
    A --> E["Execute Action in Environment"]
    E --> S["Store Transition in Replay Buffer"]
    S --> SA["Sample Random Batch from Replay Buffer"]
    SA --> U["Update Critic by Minimizing Loss:
    L = (r + γQ'(s',μ'(s')) - Q(s,a))²"]
    U --> UA["Update Actor Using Policy Gradient:
    ∇θμJ ≈ ∇aQ(s,a)|a=μ(s) · ∇θμμ(s)"]
    UA --> UT["Soft Update Target Networks"]
    UT --> N{"Episode
    Ended?"}
    N -->|"No"| A
    N -->|"Yes"| R
```

Where:
- Q': Target critic network
- μ': Target actor network
- γ: Discount factor

The actor is updated by following the gradient of the critic's evaluation with respect to the actions.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:136-206](), [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:207-234]()

## Agent Implementation

The DDPG agent combines all components and handles interactions with the environment:

```mermaid
classDiagram
    class Agent {
        +actor: Actor
        +critic: Critic
        +actor_target: Actor
        +critic_target: Critic
        +memory: ReplayBuffer
        +get_action(state)
        +_soft_update_target()
        +_update_networks()
        +learn()
        +save_model()
        +load_model()
    }
```

Key hyperparameters in the DDPG implementation include:
- Learning rates for actor and critic
- Discount factor (gamma)
- Soft update coefficient (tau)
- Exploration noise scale
- Batch size
- Replay buffer size

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:65-248]()

## Algorithm Pseudocode

The complete DDPG algorithm can be summarized as:

```
Initialize actor network μ(s|θμ) and critic network Q(s,a|θQ) with random weights
Initialize target networks μ'(s|θμ') ← μ(s|θμ) and Q'(s,a|θQ') ← Q(s,a|θQ)
Initialize replay buffer R

For episode = 1 to M:
    Initialize random process N for action exploration
    Receive initial state s1
    
    For t = 1 to T:
        Select action at = μ(st|θμ) + Nt (add exploration noise)
        Execute action at and observe reward rt and new state st+1
        Store transition (st, at, rt, st+1) in R
        
        Sample random minibatch of N transitions (si, ai, ri, si+1) from R
        
        Set yi = ri + γQ'(si+1, μ'(si+1|θμ')|θQ')
        Update critic by minimizing the loss: L = 1/N Σ(yi - Q(si, ai|θQ))²
        
        Update actor using the sampled policy gradient:
        ∇θμJ ≈ 1/N Σ∇aQ(s, a|θQ)|a=μ(s) · ∇θμμ(s|θμ)
        
        Update target networks:
        θQ' ← τθQ + (1-τ)θQ'
        θμ' ← τθμ + (1-τ)θμ'
    End For
End For
```

Sources: [readme.md:527-544](), [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:136-206]()

## Usage and Configuration

To use the DDPG implementation, you need to set appropriate hyperparameters. The main configuration parameters include:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| env | Gym environment name | "LunarLanderContinuous-v2" |
| hidden_size | Hidden layer size for networks | 256 |
| lr_a | Actor learning rate | 1e-4 to 1e-3 |
| lr_c | Critic learning rate | 1e-3 to 1e-4 |
| reward_decay | Discount factor (gamma) | 0.99 |
| tau | Soft update coefficient | 0.001 to 0.01 |
| act_noise | Action noise scale for exploration | 0.1 to 0.2 |
| batch_size | Batch size for training | 64 to 256 |
| mem_size | Replay buffer size | 1e6 |

These parameters can be adjusted based on the specific environment and task.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml:1-28]()

## Comparison with Other Algorithms

### Advantages of DDPG

1. **Continuous Actions**: Unlike DQN which only works with discrete action spaces, DDPG can handle continuous action spaces.
2. **Deterministic Policy**: Using a deterministic policy can be more efficient in continuous action spaces than stochastic policies.
3. **Off-Policy Learning**: DDPG can learn from experiences generated by any policy, which allows for more efficient data utilization.

### Limitations and Extensions

1. **Overestimation Bias**: Like Q-learning, DDPG tends to overestimate Q-values. This is addressed in TD3 with twin critics.
2. **Sensitive to Hyperparameters**: Performance can vary significantly with different hyperparameter settings.
3. **Limited Exploration**: The simple noise-based exploration can be inefficient. SAC improves this with entropy maximization.

```mermaid
flowchart LR
    DQN["DQN
    (Discrete Actions)"] --> DDPG["DDPG
    (Continuous Actions)"]
    AC["Actor-Critic"] --> DDPG
    DDPG --> TD3["TD3
    (Twin Critics & Delayed Updates)"]
    DDPG --> SAC["SAC
    (Entropy Maximization)"]
    DDPG --> MADDPG["MADDPG
    (Multi-Agent Extension)"]
```

DDPG serves as a foundation for more advanced algorithms like TD3, SAC, and MADDPG, each addressing specific limitations of the original algorithm.

Sources: [readme.md:320-395](), [readme.md:527-544]()

## Conclusion

DDPG is a powerful actor-critic algorithm that extends reinforcement learning to continuous action spaces. It combines the strengths of DQN (experience replay, target networks) with deterministic policy gradients. While it has some limitations, it has served as the foundation for many advanced algorithms and remains a popular choice for continuous control tasks.

---

# Page: Twin Delayed DDPG (TD3)

# Twin Delayed DDPG (TD3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md](TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md)

</details>



## Purpose and Scope

This document details the implementation of Twin Delayed Deep Deterministic Policy Gradient (TD3) in the reinforcement learning repository. TD3 is an actor-critic algorithm designed to address key limitations of the original DDPG algorithm for continuous action spaces. If you're looking for information about the original DDPG algorithm, see [Deep Deterministic Policy Gradient (DDPG)](#4.3).

TD3 introduces three critical improvements to enhance stability and performance:
1. Twin critics to reduce overestimation bias
2. Delayed policy updates for improved stability 
3. Target policy smoothing through noise addition

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:10-13]()

## Algorithm Overview

TD3 builds upon DDPG by implementing several techniques to address the overestimation bias problem common in deterministic policy gradient methods. The algorithm maintains six neural networks:
- Actor network
- Target actor network
- Two critic networks (twins)
- Two target critic networks

These components work together to create a more stable and efficient learning process for continuous control tasks.

### TD3 Architecture

```mermaid
graph TD
    subgraph "TD3 Agent"
        A["Actor Network"] --> |"Actions"|C1["Critic Network 1"]
        A --> |"Actions"|C2["Critic Network 2"]
        
        AT["Target Actor Network"] -.-> |"Soft Update τ"|A
        CT1["Target Critic Network 1"] -.-> |"Soft Update τ"|C1
        CT2["Target Critic Network 2"] -.-> |"Soft Update τ"|C2
        
        C1 & C2 --> |"Min Q-value"|AL["Actor Learning"]
        AL --> |"Delayed Updates"|A
        
        M["ReplayBuffer"] --> |"Experience Batches"|TD3U["TD3 Update Process"]
        TD3U --> C1 & C2 & A
    end
    
    E["Environment"] <--> |"State, Action, Reward, Next State"|M
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:15-248](), [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:9-13]()

## Key Components

### Actor Network

The actor network is responsible for determining the action to take given a state. In TD3, it's implemented as a neural network that outputs actions within the environment's action space.

```mermaid
graph LR
    subgraph "Actor Network"
        I["Input Layer (State)"] --> H1["Hidden Layer 1 (ReLU)"]
        H1 --> H2["Hidden Layer 2 (ReLU)"]
        H2 --> O["Output Layer (Tanh)"]
    end
    
    S["State"] --> I
    O --> A["Action"]
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:15-32]()

### Twin Critics

TD3 employs two critic networks to mitigate overestimation bias, similar to Double DQN. Each critic independently estimates Q-values, and the minimum of these estimates is used when updating the networks.

```mermaid
graph TD
    subgraph "Twin Critic Architecture"
        I["Input (State + Action)"] --> C1["Critic 1"]
        I --> C2["Critic 2"]
        
        subgraph "Critic 1"
            C1_H1["Hidden Layer 1 (ReLU)"] --> C1_H2["Hidden Layer 2 (ReLU)"]
            C1_H2 --> C1_O["Output (Q-value 1)"]
        end
        
        subgraph "Critic 2"
            C2_H1["Hidden Layer 1 (ReLU)"] --> C2_H2["Hidden Layer 2 (ReLU)"]
            C2_H2 --> C2_O["Output (Q-value 2)"]
        end
        
        C1_O & C2_O --> Min["Min Q-value"]
    end
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:35-62]()

### Replay Buffer

The replay buffer stores transitions (state, action, reward, next state, done) and provides random batches for off-policy learning.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py:6-35]()

## Implementation Details

### Network Architectures

Both the actor and critic networks use similar multi-layer perceptron architectures:

#### Actor Network
- Input layer: State dimension
- Hidden layers: Two fully connected layers with ReLU activation
- Output layer: Action dimension with Tanh activation

#### Critic Networks
- Input layer: State dimension + Action dimension
- Hidden layers: Two fully connected layers with ReLU activation
- Output layer: Single Q-value

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:15-62]()

### TD3 Training Flow

```mermaid
flowchart TD
    subgraph "TD3 Training Process"
        Initialize["Initialize Networks"] --> Loop["Training Loop"]
        Loop --> CollectExp["Collect Experience"]
        CollectExp --> Store["Store in Replay Buffer"]
        Store --> Sample["Sample Batch"]
        Sample --> UpdateCritic["Update Critics"]
        UpdateCritic --> CheckDelay["Check Policy Delay"]
        CheckDelay --> |"If iteration % policy_delay == 0"| UpdateActor["Update Actor"]
        CheckDelay --> |"Else"| Skip["Skip Actor Update"]
        UpdateActor --> SoftUpdate["Soft Update Target Networks"]
        Skip --> NextIter["Next Iteration"]
        SoftUpdate --> NextIter
        NextIter --> |"Continue"| Loop
    end
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:136-205]()

### Key Techniques

#### 1. Twin Critics for Reducing Overestimation Bias

TD3 uses two critic networks and takes the minimum of their predictions to form the target value:

```
q1_tar, q2_tar = self.critic_target.forward(s_, target_action)
q_tar = t.min(q1_tar, q2_tar)
```

This technique helps combat the tendency of Q-learning methods to overestimate action values.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:167-168]()

#### 2. Delayed Policy Updates

The actor network is updated less frequently than the critic networks to allow the critics to converge to better estimates before updating the policy:

```
if i % self.policy_delay == 0:
    # Actor update code...
    # Target networks soft update...
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:184-196]()

#### 3. Target Policy Smoothing

TD3 adds noise to target actions to regularize the policy and make it more robust to estimation errors:

```
epsilon = t.randn_like(target_action)*self.target_noise
epsilon = t.clamp(epsilon, -self.tar_noise_clip, +self.tar_noise_clip)
target_action = target_action+epsilon
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:158-165]()

### Hyperparameters

The implementation uses several key hyperparameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `policy_delay` | How many critic updates before an actor update | 2 |
| `tau` | Soft update coefficient for target networks | 0.01 |
| `act_noise` | Noise added to actions during exploration | 0.1 |
| `target_noise` | Noise added to target actions | 0.2 |
| `tar_noise_clip` | Clipping value for target noise | 0.5 |
| `lr_a` | Actor learning rate | 4.0e-4 |
| `lr_c` | Critic learning rate | 4.0e-4 |
| `hidden_size` | Hidden layer size for networks | 256 |
| `repeat_times` | Number of update iterations per episode | 50 |

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml:3-28]()

## Training Process

The training process involves:

1. Collecting experience by interacting with the environment
2. Storing transitions in the replay buffer
3. Sampling batches from the buffer
4. Updating the critic networks
5. Periodically updating the actor network
6. Soft-updating the target networks

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "TD3 Agent"
    participant Actor as "Actor Network"
    participant Critic as "Twin Critics"
    participant Buffer as "Replay Buffer"
    
    loop For each episode
        Agent->>Env: Reset environment
        Env->>Agent: Initial state s
        
        loop Until episode ends
            Agent->>Actor: Get action a = π(s) + noise
            Agent->>Env: Take action a
            Env->>Agent: Return s', r, done
            Agent->>Buffer: Store (s, a, r, s', done)
            Agent->>Agent: s = s'
        end
        
        loop repeat_times
            Agent->>Buffer: Sample batch
            Buffer->>Agent: Return batch of transitions
            Agent->>Critic: Update critics
            
            alt i % policy_delay == 0
                Agent->>Actor: Update actor
                Agent->>Agent: Soft update target networks
            end
        end
    end
```

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:207-234]()

## Variants and Extensions

### TD3 with Prioritized Experience Replay

The repository includes experiments with TD3 using Prioritized Experience Replay (PER), which can prioritize important transitions.

Findings suggest that while PER can improve performance, it may slow down training by approximately 17% compared to standard TD3.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:28-40]()

### TD3 with Hindsight Experience Replay

TD3 has also been tested with Hindsight Experience Replay (HER), which is particularly useful for sparse reward environments by artificially creating rewarding experiences.

HER works with all off-policy algorithms but needs environment-specific goal and reward calculations.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:42-83]()

## Performance Considerations

According to the implementation notes, several factors can significantly impact TD3's performance:

1. **Tau value**: Values that are too aggressive (e.g., 0.1, 0.5) can disrupt training, while values that are too small (e.g., 0.005) can make network convergence slow.

2. **Learning rate**: Needs careful tuning to balance speed and stability.

3. **Policy noise parameters**: Inappropriate values for `policy_noise` and `noise_clip` can negatively affect the network's ability to evaluate value functions accurately.

4. **Update frequency**: The implementation uses multiple gradient updates per environment interaction (50 by default), which significantly improves sample efficiency.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:18-26]()

## Comparison with DDPG

TD3 addresses several limitations of the original DDPG algorithm:

| Feature | DDPG | TD3 |
|---------|------|-----|
| Critic Architecture | Single critic | Twin critics |
| Policy Updates | After every critic update | Delayed (every `policy_delay` critic updates) |
| Target Actions | No noise | Target policy smoothing with clipped noise |
| Overestimation Bias | Susceptible | Reduced through twin critics |
| Stability | Can be unstable | More stable due to delayed updates |

For more information on the original DDPG algorithm, see [Deep Deterministic Policy Gradient (DDPG)](#4.3).

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:9-13]()

## Using TD3 in the Repository

### Training

To train a TD3 agent, run the `train.py` script with the appropriate settings in `settings.yaml`:

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py:1-14]()

### Testing

For testing a trained TD3 agent, use the `predict.py` script with the path to the saved actor model specified in `settings.yaml`:

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py:1-35]()

## Related Pages

- [Deep Deterministic Policy Gradient (DDPG)](#4.3)
- [Soft Actor-Critic (SAC)](#4.5)
- [Actor-Critic Methods](#4)
- [Prioritized Experience Replay](#2.4)
- [Hindsight Experience Replay (HER)](#6.1)

---

# Page: Soft Actor-Critic (SAC)

# Soft Actor-Critic (SAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ActorCritic(AC)/readme.md](ActorCritic(AC)/readme.md)
- [SoftActorCritic(SAC)/SoftActorCritic/models.py](SoftActorCritic(SAC)/SoftActorCritic/models.py)
- [SoftActorCritic(SAC)/SoftActorCritic/predict.py](SoftActorCritic(SAC)/SoftActorCritic/predict.py)
- [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml](SoftActorCritic(SAC)/SoftActorCritic/settings.yaml)
- [SoftActorCritic(SAC)/SoftActorCritic/train.py](SoftActorCritic(SAC)/SoftActorCritic/train.py)
- [SoftActorCritic(SAC)/readme.md](SoftActorCritic(SAC)/readme.md)

</details>



## Purpose and Scope

This document describes the Soft Actor-Critic (SAC) implementation in the repository. SAC is an off-policy actor-critic algorithm that maximizes both expected return and entropy, making it particularly effective for continuous action space environments. The implementation includes the core SAC algorithm with twin critics, automatic entropy tuning, and experience replay.

For other actor-critic methods like A2C or DDPG, see [Actor-Critic Methods](#4).

## Algorithm Overview

Soft Actor-Critic is a state-of-the-art reinforcement learning algorithm that combines several key innovations:

- **Maximum entropy reinforcement learning**: Encourages exploration by maximizing entropy while also maximizing rewards
- **Off-policy learning**: Uses experience replay for sample-efficient learning
- **Actor-critic architecture**: Separates policy and value estimation with dedicated networks
- **Twin critics**: Reduces overestimation bias in Q-value estimation
- **Stochastic policy**: Uses a parameterized Gaussian policy with tanh transformation

SAC addresses limitations of other algorithms:
- More stable than DDPG and TD3
- More sample-efficient than PPO and TRPO
- Better exploration than deterministic policy methods

Sources: [SoftActorCritic(SAC)/readme.md:21-31]()

## Architecture

### SAC Component Structure

```mermaid
flowchart TB
    subgraph "SAC Architecture"
        Actor["Actor Network (Gaussian Policy)"]
        Critic1["Critic Network 1 (Q-value)"]
        Critic2["Critic Network 2 (Q-value)"]
        TargetCritic1["Target Critic Network 1"]
        TargetCritic2["Target Critic Network 2"]
        Alpha["Temperature Parameter (α)"]
        ReplayBuffer["Experience Replay Buffer"]
        
        Actor --> |"Actions a ~ π(a|s)"| Critic1 & Critic2
        Critic1 & Critic2 --> |"min(Q1, Q2)"| Loss["Loss Functions"]
        TargetCritic1 -.-> |"Soft Update τ"| Critic1
        TargetCritic2 -.-> |"Soft Update τ"| Critic2
        Alpha --> |"Entropy Weight"| Loss
        ReplayBuffer --> |"Batches (s,a,r,s',d)"| Loss
        Loss --> |"Backpropagation"| Actor & Critic1 & Critic2 & Alpha
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:14-142](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:207-230]()

### Network Implementation Details

```mermaid
flowchart LR
    subgraph "Actor Network"
        state1["State Input"] --> fc1_a["FC(state_dim, hidden_size)"] 
        fc1_a --> relu1_a["ReLU"] 
        relu1_a --> fc2_a["FC(hidden_size, hidden_size)"] 
        fc2_a --> relu2_a["ReLU"]
        relu2_a --> mean["FC(hidden_size, action_dim)"]
        relu2_a --> log_std["FC(hidden_size, action_dim)"]
        mean & log_std --> normal["Normal Distribution"]
        normal --> tanh["tanh Transformation"]
        tanh --> action["Action Output"]
    end
    
    subgraph "Critic Network"
        state2["State Input"] & action2["Action Input"] --> concat["Concatenate"]
        concat --> fc1_c["FC(state_dim+action_dim, hidden_size)"]
        fc1_c --> relu1_c["ReLU"]
        relu1_c --> fc2_c["FC(hidden_size, hidden_size)"]
        fc2_c --> relu2_c["ReLU"]
        relu2_c --> q_value["FC(hidden_size, 1)"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:14-100](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:103-140]()

## Key Components

### Actor Network

The actor network in SAC outputs a probability distribution over actions rather than a deterministic action. It takes a state as input and produces:

1. The mean of the action distribution
2. The log standard deviation of the action distribution

The network uses a tanh Gaussian policy, which transforms a Gaussian distribution through a tanh function to bound actions to a valid range.

Key Actor features:
- Reparameterization trick for differentiable sampling
- Bound on log standard deviation to prevent numerical issues
- Tanh transformation to constrain the action space

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:14-100]()

### Twin Critics

The SAC implementation uses twin critics to reduce overestimation bias in Q-value estimation:

1. Each critic takes a state-action pair as input and outputs a Q-value
2. During training, the minimum Q-value from both critics is used
3. Each critic has its own target network for stable training

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:103-140](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:217-230]()

### Temperature Parameter (α)

The temperature parameter α controls the trade-off between exploration (entropy maximization) and exploitation (reward maximization):

- Higher α values encourage more exploration
- Lower α values prioritize reward maximization
- The implementation supports both fixed α and automatic tuning

For automatic tuning, α is updated to maintain a target entropy level. The target entropy is typically set to -|A|, where |A| is the dimensionality of the action space.

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:232-237](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:314-330]()

### Experience Replay Buffer

The experience replay buffer stores transitions (state, action, reward, next state, done) and provides random sampling for off-policy learning.

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:203-204]()

## Training Process

### Overall Training Flow

```mermaid
flowchart TD
    Start["Start Training"] --> Init["Initial Exploration to Fill Buffer"]
    Init --> MainLoop["Main Training Loop"]
    MainLoop --> Collect["Collect Experience with Current Policy"]
    Collect --> UpdateLoop["Network Update Loop"]
    UpdateLoop --> Sample["Sample Batch from Replay Buffer"]
    Sample --> UpdateAlpha["Update Temperature α (if adaptive)"]
    UpdateAlpha --> UpdateActor["Update Actor Network"]
    UpdateActor --> UpdateCritic["Update Twin Critics"]
    UpdateCritic --> UpdateTarget["Soft Update Target Networks"]
    UpdateTarget --> EvalCheck{"Evaluation Interval?"}
    EvalCheck -- "Yes" --> Evaluate["Evaluate Policy"]
    EvalCheck -- "No" --> SaveCheck
    Evaluate --> SaveCheck{"Save Interval?"}
    SaveCheck -- "Yes" --> Save["Save Model"]
    SaveCheck -- "No" --> LoopCheck
    Save --> LoopCheck{"Training Complete?"}
    LoopCheck -- "No" --> Collect
    LoopCheck -- "Yes" --> End["End Training"]
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:247-286]()

### Network Update Steps

The update process involves several key steps:

1. **Temperature Update (if adaptive)**
   ```python
   alpha_loss = -(self.log_alpha * (log_prob + self.target_entropy).detach()).mean()
   ```

2. **Actor Update**
   ```python
   q_actions_ = torch.min(self.critic1(obses, actions_), self.critic2(obses, actions_))
   actor_loss = (alpha * log_prob - q_actions_).mean()
   ```

3. **Critics Update**
   ```python
   target_qvalue_next = torch.min(target_q1, target_q2) - alpha * log_prob_next
   target_qvalue = self.reward_scale * rewards + inverse_dones * self.reward_decay * target_qvalue_next
   loss_c1 = 0.5 * F.mse_loss(q1_val, target_qvalue.detach())
   loss_c2 = 0.5 * F.mse_loss(q2_val, target_qvalue.detach())
   ```

4. **Target Networks Soft Update**
   ```python
   target_param.data.copy_(tau * param.data + (1 - tau) * target_param.data)
   ```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:288-391](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:419-429]()

## Configuration Parameters

The SAC implementation provides several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `hiddenlayer_size` | Size of hidden layers in networks | 256 |
| `lr_actor` | Learning rate for the actor | 1.0e-4 |
| `lr_critic` | Learning rate for the critics | 1.0e-4 |
| `tau` | Soft update coefficient | 0.05 |
| `reward_scale` | Reward scaling factor | 1.0 |
| `gamma` | Discount factor | 0.99 |
| `log_std_max` | Maximum log standard deviation | 2.5 |
| `log_std_min` | Minimum log standard deviation | -20 |
| `entropy_weights` | Fixed entropy weight (α) or None for automatic | 0.2 |
| `target_update_interval` | Update interval for target networks | 5 |
| `update_cycles` | Number of updates per environmental step | 25 |
| `buffer_size` | Size of replay buffer | 1.0e+6 |
| `batch_size` | Batch size for updates | 8192 |
| `init_exploration_steps` | Initial exploration steps to fill buffer | 8192 |

Sources: [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml:1-52]()

## Usage Examples

### Training a SAC Agent

The `train.py` script demonstrates how to initialize and train a SAC agent:

1. Load configuration from `settings.yaml`
2. Create a gym environment
3. Initialize the SAC agent with the environment and configuration
4. Call the `learn` method to start training

Sources: [SoftActorCritic(SAC)/SoftActorCritic/train.py:1-45]()

### Using a Trained SAC Agent

The `predict.py` script shows how to load and use a trained SAC agent:

1. Load the trained actor network
2. Run the agent in the environment using the trained policy
3. The policy uses only the mean for action selection during evaluation

Sources: [SoftActorCritic(SAC)/SoftActorCritic/predict.py:1-39]()

## Advanced Features

### Automatic Temperature Tuning

The implementation supports automatic tuning of the temperature parameter α. When `entropy_weights` is set to `None`, the temperature is treated as a learnable parameter and updated to maintain a target entropy level:

```python
alpha_loss = -(self.log_alpha * (log_prob + self.target_entropy).detach()).mean()
```

The target entropy is set to -|A|, where |A| is the action space dimension.

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:232-237](), [SoftActorCritic(SAC)/SoftActorCritic/models.py:314-330]()

### Prioritized Experience Replay

The implementation can be extended with Prioritized Experience Replay (PER) to improve sample efficiency, especially in environments with sparse rewards. This is mentioned in the readme but not implemented in the base version.

Sources: [SoftActorCritic(SAC)/readme.md:74-76]()

## Related Extensions

For an extended version of SAC that implements Prioritized Experience Replay, see [SAC with Prioritized Experience Replay](#4.6).

The repository also contains implementations of other actor-critic methods:
- [Deep Deterministic Policy Gradient (DDPG)](#4.3)
- [Twin Delayed DDPG (TD3)](#4.4)

Sources: [SoftActorCritic(SAC)/readme.md:32-36]()

---

# Page: SAC with Prioritized Experience Replay

# SAC with Prioritized Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py)

</details>



This page documents the implementation of Soft Actor-Critic (SAC) with Prioritized Experience Replay (PER) in the repository. This combination enhances the standard SAC algorithm by incorporating prioritized sampling of experiences, improving learning efficiency in continuous action space environments. For information about the standard SAC implementation without PER, see [Soft Actor-Critic (SAC)](#4.5).

## Algorithm Overview

Soft Actor-Critic with Prioritized Experience Replay combines two powerful reinforcement learning techniques:

1. **Soft Actor-Critic (SAC)**: An off-policy actor-critic algorithm that maximizes both expected return and entropy, encouraging exploration while learning optimal policies.

2. **Prioritized Experience Replay (PER)**: A memory management technique that prioritizes important transitions based on their TD error, allowing the agent to learn more efficiently from experiences with higher educational value.

```mermaid
graph TD
    subgraph "SAC with PER Architecture"
        actor["Actor Network"]
        critic1["Critic Network 1"]
        critic2["Critic Network 2"]
        target_critic1["Target Critic 1"]
        target_critic2["Target Critic 2"]
        per["Prioritized Experience Replay"]
        sumtree["SumTree Data Structure"]
        
        actor --> |"actions"| critic1 & critic2
        per --> |"prioritized samples"| critic1 & critic2 & actor
        per --> |"uses"| sumtree
        critic1 & critic2 --> |"TD errors"| per
        
        critic1 -.-> |"soft update"| target_critic1
        critic2 -.-> |"soft update"| target_critic2
        
        target_critic1 & target_critic2 --> |"target Q-values"| critic1 & critic2
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:143-482](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:100-179]()

## Key Components

### Actor Network

The Actor network takes a state as input and outputs the mean and log standard deviation of a continuous action distribution.

```mermaid
graph LR
    subgraph "Actor Network"
        input["State Input"] --> fc1["FC Layer 1"]
        fc1 --> relu1["ReLU"]
        relu1 --> fc2["FC Layer 2"]
        fc2 --> relu2["ReLU"]
        relu2 --> mean["Mean"] & log_std["Log Std"]
        log_std --> clamp["Clamp log_std_min to log_std_max"]
        mean & clamp --> reparameterize["Reparameterization Trick"]
        reparameterize --> tanh["Tanh Squashing"] --> action["Action"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:14-100]()

The Actor employs several key methods:
- `forward()`: Produces mean and standard deviation of the action distribution
- `sample_normal()`: Samples actions using the reparameterization trick
- `choose_action()`: Selects actions for environment interaction

### Critic Networks

The implementation uses twin Critic networks to mitigate Q-value overestimation bias. Each critic evaluates state-action pairs to output Q-values.

```mermaid
graph LR
    subgraph "Critic Network"
        input["State + Action Input"] --> fc1["FC Layer 1"]
        fc1 --> relu1["ReLU"]
        relu1 --> fc2["FC Layer 2"]
        fc2 --> relu2["ReLU"]
        relu2 --> q_value["Q-Value"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:103-141]()

### Prioritized Experience Replay (PER)

The PER buffer is responsible for storing transitions and sampling them based on their priority. It uses a SumTree data structure for efficient priority-based sampling.

```mermaid
graph TD
    subgraph "Prioritized Experience Replay"
        store["store_transition()"] --> tree["SumTree"]
        sample["sample_buffer()"] --> tree
        update["batch_update()"] --> tree
        
        subgraph "SumTree"
            root["Root Node (Total Priority)"]
            internal["Internal Nodes"]
            leaf["Leaf Nodes (Transition Priorities)"]
            data["Transition Data"]
            
            root --> internal
            internal --> leaf
            leaf --- data
        end
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:41-179]()

The PER implementation includes:
- `SumTree` class: A binary tree structure where leaf nodes contain priorities and data
- `ProritizedExperienceReplay` class: Uses the SumTree to store and sample transitions with importance sampling

Key methods:
- `store_transition()`: Adds a new transition to the buffer with maximum priority
- `sample_buffer()`: Samples transitions based on priority and computes importance sampling weights
- `batch_update()`: Updates transition priorities based on TD errors

### Agent Class

The Agent class integrates all components and manages the training process:

```mermaid
graph TD
    subgraph "Agent"
        initialize["Initialize Networks"] --> explore["Initial Exploration"]
        explore --> train["Training Loop"]
        
        subgraph "Training Loop"
            collect["Collect Experience"] --> sample["Sample from PER"]
            sample --> update_networks["Update Networks"] 
            update_networks --> update_priorities["Update Priorities"]
            update_priorities --> update_targets["Update Target Networks"]
        end
        
        train --> evaluate["Evaluate Policy"]
        evaluate --> save["Save Models"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:143-482]()

## Configuration and Hyperparameters

The implementation uses a YAML configuration file for setting hyperparameters. Key parameters include:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Network Settings | `hiddenlayer_size`, `lr_actor`, `lr_critic`, `tau` | Neural network architecture and learning parameters |
| Training Settings | `n_episodes`, `init_exploration_steps`, `reward_scale`, `gamma` | Episode count, exploration, and reward management |
| Memory Settings | `buffer_size`, `batch_size`, `mem_alpha`, `mem_beta`, `beta_increment` | PER buffer configuration parameters |
| Entropy Settings | `log_std_max`, `log_std_min`, `entropy_weights` | Policy entropy-related parameters |
| Evaluation Settings | `eval_interval`, `eval_episodes` | Policy evaluation frequency and episodes |

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/settings.yaml:1-61]()

## Training Process

The SAC with PER training process follows these steps:

1. **Initialization**: Initialize networks, target networks, and replay buffer
2. **Initial Exploration**: Fill the replay buffer with initial experiences using the current policy
3. **Training Loop**:
   - Collect experiences using the current policy
   - Sample prioritized batches from the replay buffer
   - Compute TD errors and update Actor and Critic networks
   - Update transition priorities based on new TD errors
   - Periodically update target networks through soft updates
   - Optionally update entropy coefficient (α) if adaptive entropy is enabled
4. **Evaluation**: Periodically evaluate policy performance
5. **Saving**: Save model checkpoints at specified intervals

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:256-296](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py:1-51]()

### Update Process Detail

```mermaid
graph TB
    subgraph "Network Update Flow"
        sample["Sample Prioritized Batch"] --> actions["Generate Actions & Log Probs"]
        
        actions --> update_alpha["Update Entropy Weight α"]
        actions --> update_actor["Update Actor"]
        
        sample --> q_current["Compute Current Q-values"]
        actions --> q_target["Compute Target Q-values"]
        
        q_current & q_target --> td_error["Compute TD Errors"]
        td_error --> update_critics["Update Critics"]
        td_error --> update_priorities["Update Transition Priorities"]
        
        update_critics --> update_targets["Update Target Networks"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:297-403]()

## PER-specific Enhancements

The PER implementation in this codebase introduces several key enhancements to the standard SAC algorithm:

1. **Priority-based Sampling**: Transitions with higher TD errors are sampled more frequently, focusing learning on more informative experiences
2. **Importance Sampling Weights**: Corrects the bias introduced by non-uniform sampling
3. **Progressive Beta Annealing**: The importance sampling correction factor (β) increases gradually to reduce bias as training progresses
4. **Sum-Tree Data Structure**: Enables efficient O(log n) sampling operations proportional to priority

When updating the critic networks, the implementation uses importance sampling weights to scale the TD errors:

```
loss_c1 = 0.5*(t.pow(tderr1, 2)*ISWeights).mean()
loss_c2 = 0.5*(t.pow(tderr2, 2)*ISWeights).mean()
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:375-376](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:100-179]()

## Inference and Evaluation

For evaluation and inference, the implementation provides:

1. **Evaluation During Training**: The `_eval()` method evaluates the current policy periodically without exploration
2. **Standalone Prediction**: The `predict.py` script loads a trained actor model for deployment and visualization

During evaluation, the agent uses deterministic actions by taking the mean of the policy distribution without sampling:

```python
mean, _ = self.actor.forward(obs_tensor)
action = t.tanh(mean).detach().cpu().numpy()[0]
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:444-466](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py:1-40]()

## Advantages and Considerations

SAC with PER offers several advantages over standard SAC:

1. **Improved Sample Efficiency**: Learns more efficiently by focusing on the most informative transitions
2. **Enhanced Exploration-Exploitation Balance**: Combines entropy maximization with prioritized sampling
3. **Stabilized Learning**: Twin critics and target networks reduce overestimation bias and improve stability

However, it also introduces additional complexity and computational overhead:
- SumTree maintenance requires additional computation
- Importance sampling weights are needed to correct the sampling bias
- More hyperparameters to tune (α, β, β increment)

## Conclusion

The SAC with PER implementation provides a powerful, sample-efficient algorithm for continuous control tasks. It combines the exploration benefits of entropy maximization with the learning efficiency of prioritized sampling, resulting in an algorithm that can learn complex policies with fewer environment interactions.

---

# Page: Multi-Agent Methods

# Multi-Agent Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml](MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/config.yaml](MultiAgentDeepDeterministicPolicyGradient/config.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/memory.py](MultiAgentDeepDeterministicPolicyGradient/memory.py)
- [MultiAgentDeepDeterministicPolicyGradient/models.py](MultiAgentDeepDeterministicPolicyGradient/models.py)
- [MultiAgentDeepDeterministicPolicyGradient/predict.py](MultiAgentDeepDeterministicPolicyGradient/predict.py)
- [MultiAgentDeepDeterministicPolicyGradient/readme.md](MultiAgentDeepDeterministicPolicyGradient/readme.md)
- [MultiAgentDeepDeterministicPolicyGradient/train.py](MultiAgentDeepDeterministicPolicyGradient/train.py)
- [MultiAgentDeepDeterministicPolicyGradient/utils.py](MultiAgentDeepDeterministicPolicyGradient/utils.py)

</details>



This page provides an overview of multi-agent reinforcement learning algorithms implemented in the repository, with a focus on the Multi-Agent Deep Deterministic Policy Gradient (MADDPG) algorithm. Multi-agent reinforcement learning extends traditional RL techniques to environments where multiple agents interact, requiring coordination, cooperation, or competition strategies.

For information about single-agent policy gradient methods like DDPG, see [Actor-Critic Methods](#4) and specifically [Deep Deterministic Policy Gradient (DDPG)](#4.3).

## Introduction to Multi-Agent Reinforcement Learning

Multi-agent reinforcement learning (MARL) addresses environments where multiple agents operate simultaneously, each making decisions that affect the environment and other agents. This introduces several challenges not present in single-agent RL:

1. **Non-stationarity**: As other agents learn and change their policies, the environment becomes non-stationary from the perspective of any individual agent
2. **Coordination**: Agents may need to coordinate their actions to achieve common goals
3. **Credit assignment**: Determining which agent's actions contributed to rewards can be difficult
4. **Scalability**: Performance often degrades as the number of agents increases

### Centralized Training with Decentralized Execution

A key paradigm in MARL is "centralized training with decentralized execution" which addresses these challenges by:

- During training, allowing critics to use global information (all agents' observations and actions)
- During execution, having actors use only local information (individual agent's observations)

This approach helps manage non-stationarity while maintaining scalability during execution.

```mermaid
graph TD
    subgraph "MARL Paradigm"
        direction LR
        subgraph "Centralized Training" 
            CTraining["Global Information Available"]
            CTraining --> |"Train Critics"| GlobalInfo["All Agents'\n Observations & Actions"]
        end
        
        subgraph "Decentralized Execution"
            DExecution["Only Local Information"]
            DExecution --> |"Deploy Actors"| LocalInfo["Individual Agent's\n Observations Only"]
        end
    end
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:1-340]()

## Multi-Agent Deep Deterministic Policy Gradient (MADDPG)

MADDPG extends DDPG to multi-agent settings by using the centralized training with decentralized execution paradigm. The algorithm was introduced in the paper "Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments" and is designed to handle environments with continuous action spaces.

### MADDPG Architecture

```mermaid
graph TD
    subgraph "Environment"
        env["Multi-Agent Environment"]
    end
    
    subgraph "Agent System"
        subgraph "Agent 1"
            actor1["Actor Network"]
            critic1["Critic Network"]
            tactor1["Target Actor"]
            tcritic1["Target Critic"]
        end
        
        subgraph "Agent 2"
            actor2["Actor Network"]
            critic2["Critic Network"]
            tactor2["Target Actor"]
            tcritic2["Target Critic"]
        end
        
        buffer["Replay Buffer"]
    end
    
    %% Information flow during execution
    env -- "Observations 1" --> actor1
    env -- "Observations 2" --> actor2
    actor1 -- "Actions 1" --> env
    actor2 -- "Actions 2" --> env
    
    %% Information flow during training
    env -- "Rewards, Next States" --> buffer
    buffer -- "Experience Batches" --> critic1 & critic2
    
    %% Critic evaluates all agents' actions
    actor1 & actor2 -- "Actions" --> critic1 & critic2
    
    %% Update flows
    critic1 -- "Gradients" --> actor1
    critic2 -- "Gradients" --> actor2
    
    %% Soft updates
    actor1 -- "Soft Update" --> tactor1
    critic1 -- "Soft Update" --> tcritic1
    actor2 -- "Soft Update" --> tactor2
    critic2 -- "Soft Update" --> tcritic2
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:103-339](), [MultiAgentDeepDeterministicPolicyGradient/readme.md:1-26]()

### Key Features of MADDPG

1. **Actor Networks**: Each agent has its own actor network that maps only its observations to actions
2. **Critic Networks**: Each agent has a critic network that evaluates actions of all agents given all observations
3. **Centralized Critics**: During training, critics have access to all agents' observations and actions
4. **Decentralized Actors**: During execution, actors only use their own observations
5. **Experience Replay**: Transitions are stored in a replay buffer and sampled for training
6. **Target Networks**: Each agent has target actor and critic networks for stability

## Implementation Details

The repository implements MADDPG for cooperative multi-agent environments, with a focus on scenarios from the Multi-Agent Particle Environment.

### Code Structure and Components

```mermaid
classDiagram
    class Actor {
        +action_high: float
        +action_dim: int
        +net: Sequential
        +forward(obs)
        +select_action(obs, noise_rate, epsilon)
    }
    
    class Critic {
        +action_high: float
        +net: Sequential
        +forward(obs, actions)
    }
    
    class MADDPG {
        +actors: list[Actor]
        +critics: list[Critic]
        +target_actors: list[Actor]
        +target_critics: list[Critic]
        +buffer: MemoryBuffer
        +learn()
        +_update_policy(transitions)
        +_soft_update_target(i)
        +_evaluate()
        +_save_model()
    }
    
    class MemoryBuffer {
        +capacity: int
        +n_agents: int
        +current_size: int
        +buffer: dict
        +lock: threading.Lock
        +store_transition(o, a, r, o_next)
        +_get_storage_idx(inc)
        +sample(batch_size)
    }
    
    MADDPG o-- Actor: contains
    MADDPG o-- Critic: contains
    MADDPG --> MemoryBuffer: uses
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-63](), [MultiAgentDeepDeterministicPolicyGradient/models.py:66-100](), [MultiAgentDeepDeterministicPolicyGradient/models.py:103-339](), [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

### Actor Network

The Actor network produces actions given only an agent's local observations:

- **Input**: Agent's observation (obs_dim)
- **Architecture**: 3 hidden layers with 64 neurons each and ReLU activations
- **Output**: Actions with tanh activation scaled by action_high

```python
# Architecture summary from models.py
self.net = nn.Sequential(
    nn.Linear(obs_dim, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, action_dim),
    nn.Tanh(),
)
```

The Actor also provides a `select_action` method that implements an epsilon-greedy exploration policy with Gaussian noise.

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-63]()

### Critic Network

The Critic network evaluates actions of all agents given all observations:

- **Input**: Concatenation of all agents' observations and actions
- **Architecture**: 3 hidden layers with 64 neurons each and ReLU activations
- **Output**: Scalar Q-value

```python
# Architecture summary from models.py
self.net = nn.Sequential(
    nn.Linear(sum(obs_dims) + sum(action_dims), 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 1),
)
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:66-100]()

### Memory Buffer

The Memory Buffer stores and samples transitions for all agents:

- **Storage**: Dictionary structure with separate arrays for each agent's observations, actions, rewards, and next observations
- **Sampling**: Random batch sampling for experience replay
- **Thread Safety**: Uses threading.Lock to ensure thread-safe operations

Sources: [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

### Training Process

The MADDPG training process consists of the following steps:

1. Reset the environment and initialize agent observations
2. For each step in an episode:
   - Each agent selects an action using its actor with exploration noise
   - Environment steps forward using all agents' actions
   - Transitions are stored in the replay buffer
3. When enough experience is collected, sample a batch and update policies
4. Periodically evaluate the agents' performance
5. Save the trained model

```mermaid
flowchart TB
    start["Initialize Networks\nand Replay Buffer"]
    collect["Collect Experiences\n(Each agent selects actions)"]
    store["Store Transitions\nin Replay Buffer"]
    sample["Sample Batch\nfrom Replay Buffer"]
    update["Update Critics\nand Actors"]
    soft["Soft Update\nTarget Networks"]
    eval["Periodically\nEvaluate Performance"]
    save["Save Model"]
    
    start --> collect
    collect --> store
    store --> sample
    sample --> update
    update --> soft
    soft --> eval
    eval --> collect
    eval -- "Training Complete" --> save
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:172-224](), [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34]()

### Policy Update

The policy update is a crucial component of MADDPG:

1. For each agent:
   - Compute Q-targets using the agent's target critic and all agents' target actors
   - Update the critic to minimize the TD error
   - Update the actor to maximize the expected Q-value from the critic
   - Perform soft updates of target networks

The key distinction of MADDPG is that each agent's critic network takes as input all agents' observations and actions, but its actor network only takes its own observations.

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:226-276](), [MultiAgentDeepDeterministicPolicyGradient/models.py:278-292]()

## Configuration and Usage

### Key Parameters

MADDPG has several important hyperparameters that can be configured in the `config.yaml` file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| scenario_name | Name of the multi-agent scenario | simple_tag |
| max_episode_length | Maximum steps per episode | 100 |
| time_steps | Total time steps for training | 2,000,000 |
| lr_actor | Learning rate for actor networks | 0.0001 |
| lr_critic | Learning rate for critic networks | 0.003 |
| epsilon | Initial exploration factor | 0.1 |
| noise_rate | Initial noise rate for exploration | 0.1 |
| gamma | Discount factor | 0.95 |
| tau | Soft update rate | 0.05 |
| batch_size | Batch size for training | 10000 |
| buffer_size | Size of replay buffer | 500000 |
| eval_interval | Interval between evaluations | 1000 |
| eval_episodes | Number of episodes for evaluation | 10 |

Sources: [MultiAgentDeepDeterministicPolicyGradient/config.yaml:1-30]()

### Running MADDPG Training

To train MADDPG agents, use the `train.py` script in the MultiAgentDeepDeterministicPolicyGradient directory. The script:

1. Loads configuration from `config.yaml`
2. Creates the multi-agent environment
3. Initializes the MADDPG agent
4. Starts the learning process

```bash
# Example command to run training
python MultiAgentDeepDeterministicPolicyGradient/train.py
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34]()

### Environment Setup

The repository uses the Multi-Agent Particle Environment for MADDPG experiments. The `make_env` function in `utils.py` creates and configures the environment:

```python
# Summary of environment setup
scenario = scenarios.load(args["scenario_name"] + ".py").Scenario()
world = scenario.make_world()
env = MultiAgentEnv(world, scenario.reset_world, scenario.reward, scenario.observation)
```

The default scenario is `simple_tag`, where a team of cooperating agents tries to catch a set of adversaries.

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35]()

## Results and Performance

The MADDPG implementation has been tested on multi-agent particle environments, showing increasing reward over time as the agents learn to coordinate.

Training curves from the repository show:
1. Increasing evaluation reward as training progresses
2. Decreasing actor and critic losses

Note that performance can vary depending on the specific scenario and hyperparameters.

Sources: [MultiAgentDeepDeterministicPolicyGradient/readme.md:20-25](), [MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg](), [MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg]()

## Future Directions

As noted in the repository, potential improvements to the MADDPG implementation include:

1. **Parallelization**: Converting the agent loop to multi-threaded implementation to accelerate training
2. **Advanced Exploration**: Implementing more sophisticated exploration strategies
3. **Prioritized Experience Replay**: Adding prioritization to the replay buffer
4. **Multi-Agent Hierarchical RL**: Implementing hierarchical structures for better coordination

Sources: [MultiAgentDeepDeterministicPolicyGradient/readme.md:15-17]()

---

# Page: Multi-Agent DDPG (MADDPG)

# Multi-Agent DDPG (MADDPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml](MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/config.yaml](MultiAgentDeepDeterministicPolicyGradient/config.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/memory.py](MultiAgentDeepDeterministicPolicyGradient/memory.py)
- [MultiAgentDeepDeterministicPolicyGradient/models.py](MultiAgentDeepDeterministicPolicyGradient/models.py)
- [MultiAgentDeepDeterministicPolicyGradient/predict.py](MultiAgentDeepDeterministicPolicyGradient/predict.py)
- [MultiAgentDeepDeterministicPolicyGradient/readme.md](MultiAgentDeepDeterministicPolicyGradient/readme.md)
- [MultiAgentDeepDeterministicPolicyGradient/train.py](MultiAgentDeepDeterministicPolicyGradient/train.py)
- [MultiAgentDeepDeterministicPolicyGradient/utils.py](MultiAgentDeepDeterministicPolicyGradient/utils.py)

</details>



## Purpose and Scope

This document describes the implementation of Multi-Agent Deep Deterministic Policy Gradient (MADDPG) in the reinforcement learning repository. MADDPG extends the Deep Deterministic Policy Gradient (DDPG) algorithm to multi-agent environments by using a centralized training with decentralized execution paradigm. For information about the base DDPG algorithm, see [Deep Deterministic Policy Gradient (DDPG)](#4.3).

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:103-340](), [MultiAgentDeepDeterministicPolicyGradient/readme.md:1-26]()

## Overview

MADDPG tackles the non-stationarity problem in multi-agent environments by using a centralized critic that has access to the observations and actions of all agents during training, while each agent's actor policy only has access to its own observations during execution.

### Key Features

- Centralized critic for each agent that takes all agents' observations and actions as input
- Decentralized actors that only use local observations for execution
- Experience replay buffer for stable training
- Target networks with soft updates to stabilize learning
- Noise-based exploration strategy

### MADDPG Architecture

```mermaid
graph TD
    subgraph "Environment"
        env["MultiAgentEnv"]
    end
    
    subgraph "MADDPG"
        subgraph "Agent 1"
            actor1["Actor 1"]
            critic1["Critic 1"]
            targetA1["Target Actor 1"]
            targetC1["Target Critic 1"]
        end
        
        subgraph "Agent 2"
            actor2["Actor 2"]
            critic2["Critic 2"]
            targetA2["Target Actor 2"]
            targetC2["Target Critic 2"]
        end
        
        buffer["MemoryBuffer"]
    end
    
    env -- "observations[i]" --> actor1
    env -- "observations[i]" --> actor2
    actor1 -- "action[0]" --> env
    actor2 -- "action[1]" --> env
    env -- "rewards, next_observations" --> buffer
    
    buffer -- "batch of experiences" --> critic1
    buffer -- "batch of experiences" --> critic2
    
    actor1 --> critic1
    actor2 --> critic1
    actor1 --> critic2
    actor2 --> critic2
    
    critic1 -- "gradients" --> actor1
    critic2 -- "gradients" --> actor2
    
    actor1 -.-> targetA1
    critic1 -.-> targetC1
    actor2 -.-> targetA2
    critic2 -.-> targetC2
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:103-340](), [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

## Core Components

### Network Architecture

The MADDPG implementation consists of several neural network components:

```mermaid
classDiagram
    class Actor {
        +action_high: float
        +action_dim: int
        +net: Sequential
        +forward(obs)
        +select_action(obs, noise_rate, epsilon)
    }
    
    class Critic {
        +action_high: float
        +net: Sequential
        +forward(obs, actions)
    }
    
    class MADDPG {
        +actors: List[Actor]
        +critics: List[Critic]
        +target_actors: List[Actor]
        +target_critics: List[Critic]
        +buffer: MemoryBuffer
        +learn()
        +_update_policy(transitions)
        +_soft_update_target(i)
        +_evaluate()
        +_save_model()
    }
    
    class MemoryBuffer {
        +capacity: int
        +n_agents: int
        +current_size: int
        +buffer: dict
        +lock: Thread.Lock
        +store_transition(o, a, r, o_next)
        +sample(batch_size)
    }
    
    MADDPG --> Actor : "has n"
    MADDPG --> Critic : "has n"
    MADDPG --> MemoryBuffer : "has 1"
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-100](), [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

### Actor Network

The Actor network maps observations to actions. Each agent has its own actor network that only uses that agent's observations.

```mermaid
graph LR
    obs["Observation"] --> l1["Linear(obs_dim, 64)"]
    l1 --> relu1["ReLU"]
    relu1 --> l2["Linear(64, 64)"]
    l2 --> relu2["ReLU"]
    relu2 --> l3["Linear(64, 64)"]
    l3 --> relu3["ReLU"]
    relu3 --> l4["Linear(64, action_dim)"]
    l4 --> tanh["Tanh"]
    tanh --> scale["action_high * output"]
    scale --> action["Action"]
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-63]()

### Critic Network

The Critic network evaluates state-action pairs, taking in the observations and actions of all agents to produce a Q-value.

```mermaid
graph LR
    subgraph "Inputs"
        obs["All Agent Observations"]
        act["All Agent Actions"]
    end
    
    cat["Concatenate"] --> l1["Linear(sum(obs_dims) + sum(action_dims), 64)"]
    l1 --> relu1["ReLU"]
    relu1 --> l2["Linear(64, 64)"]
    l2 --> relu2["ReLU"]
    relu2 --> l3["Linear(64, 64)"]
    l3 --> relu3["ReLU"]
    relu3 --> l4["Linear(64, 1)"]
    l4 --> qvalue["Q-Value"]
    
    obs --> cat
    act --> cat
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:66-100]()

### Memory Buffer

The MemoryBuffer implements experience replay to store and sample transitions for training.

Key features:
- Stores observations, actions, rewards, and next observations for each agent
- Thread-safe implementation with locks
- Random sampling of batches
- Efficient storage with numpy arrays

Sources: [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

## Training Process

The training process follows these steps:

1. Initialize actor and critic networks for each agent
2. Create target networks as copies of the main networks
3. For each time step:
   - Get observations from the environment
   - Select actions using current policy and exploration noise
   - Execute actions in the environment
   - Store transitions in the replay buffer
   - Sample a batch of transitions from the buffer
   - Update all agent policies
   - Update target networks with soft updates
   - Evaluate periodically

```mermaid
graph TD
    init["Initialize Networks"] --> loop["Training Loop"]
    loop --> obs["Get Observations"]
    obs --> select["Select Actions w/Noise"]
    select --> execute["Execute Actions"]
    execute --> store["Store Transitions"]
    store --> check{"Buffer Size > Batch Size?"}
    check -- "Yes" --> sample["Sample Batch"]
    sample --> updatePolicy["Update Policies"]
    updatePolicy --> updateTarget["Update Target Networks"]
    check -- "No" --> next["Next Time Step"]
    updateTarget --> eval{"Evaluation Interval?"}
    eval -- "Yes" --> evaluate["Evaluate Agents"]
    eval -- "No" --> next
    evaluate --> next
    next --> end{"Training Complete?"}
    end -- "No" --> obs
    end -- "Yes" --> save["Save Model"]
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:172-224](), [MultiAgentDeepDeterministicPolicyGradient/train.py:5-34]()

## Policy Update Mechanism

The policy update mechanism is a key part of the MADDPG algorithm:

```mermaid
graph TD
    subgraph "Critic Update"
        qNext["Calculate Q(s', a')"] --> qTarget["Q-Target = r + γQ(s', a')"]
        qTarget --> critic_loss["Critic Loss = MSE(Q-Target, Q(s, a))"]
        critic_loss --> critic_optim["Critic Optimizer Step"]
    end
    
    subgraph "Actor Update"
        actor_action["Get Actor's Actions"] --> qVal["Q-Value from Critic"]
        qVal --> actor_loss["Actor Loss = -Q(s, μ(s))"]
        actor_loss --> actor_optim["Actor Optimizer Step"]
    end
    
    subgraph "Target Network Update"
        actor_optim --> soft_update1["θ_target = τθ + (1-τ)θ_target"]
        critic_optim --> soft_update2["φ_target = τφ + (1-τ)φ_target"]
    end
```

The policy update involves:

1. Computing Q-targets using target networks
2. Updating critics to minimize TD error
3. Updating actors to maximize expected Q-value
4. Soft-updating target networks

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:226-276](), [MultiAgentDeepDeterministicPolicyGradient/models.py:278-292]()

## Configuration Parameters

The MADDPG implementation is configurable through a YAML file. Key parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| scenario_name | Name of the multi-agent scenario | simple_tag |
| max_episode_length | Maximum steps per episode | 100 |
| time_steps | Total number of training time steps | 2,000,000 |
| num_advs | Number of adversaries in environment | 1 |
| lr_actor | Learning rate for actor networks | 0.0001 |
| lr_critic | Learning rate for critic networks | 0.003 |
| epsilon | Exploration factor (random actions) | 0.1 |
| noise_rate | Noise factor for continuous actions | 0.1 |
| gamma | Reward discount factor | 0.95 |
| tau | Soft update rate for target networks | 0.05 |
| batch_size | Size of training batches | 10,000 |
| buffer_size | Capacity of experience replay buffer | 500,000 |
| eval_interval | Interval between evaluations | 1,000 |
| eval_episodes | Number of episodes for evaluation | 10 |

Sources: [MultiAgentDeepDeterministicPolicyGradient/config.yaml:1-30]()

## Implementation Details

### Actor Selection

During action selection, the actor network can use one of two modes:
1. **Exploration mode**: With probability `epsilon`, select random actions
2. **Exploitation mode**: Use the actor policy with Gaussian noise added for exploration

```python
# Simplified action selection logic
if np.random.uniform() < epsilon:
    # Random exploration
    action = np.random.uniform(-action_high, action_high, action_dim)
else:
    # Use policy with noise
    action = actor.forward(obs).numpy()
    noise = noise_rate * action_high * np.random.randn(*action.shape)
    action += noise
    action = np.clip(action, -action_high, action_high)
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:44-63]()

### Environment Handling

The environment must provide observations, rewards, and next observations for each agent. The implementation uses the `MultiAgentEnv` from the `multiagent.environment` module, with scenarios from `multiagent.scenarios`.

The `make_env` function sets up the environment and extracts important parameters:
- Number of players (all agents including adversaries)
- Number of agents (controlled agents, excluding adversaries)
- Observation shapes for each agent
- Action shapes for each agent

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35]()

## Evaluation Process

The algorithm periodically evaluates performance during training:

1. Reset the environment to a new episode
2. For each step in the evaluation episode:
   - Select actions using the current policy (without exploration noise)
   - Execute actions in the environment
   - Accumulate rewards
3. Repeat for multiple evaluation episodes
4. Return the mean reward across episodes

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:294-321]()

## Model Saving

After training, the model is saved to the specified directory. The saved model includes:
- Actor networks for each agent
- Critic networks for each agent

The filename includes a timestamp for tracking different training runs.

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:323-339]()

## Usage

To train a MADDPG agent, run the training script:

```bash
python MultiAgentDeepDeterministicPolicyGradient/train.py
```

This will use the configuration in `config.yaml` to set up the environment and agent, and begin the training process.

Sources: [MultiAgentDeepDeterministicPolicyGradient/train.py:5-34]()

## Advantages and Limitations

### Advantages

- Handles non-stationarity in multi-agent environments through centralized training
- Decentralized execution allows deployment without requiring other agents' observations
- Works in continuous action spaces
- Can be applied to cooperative, competitive, or mixed scenarios

### Limitations

- Complexity increases with the number of agents (more networks to train)
- Requires storing and processing data from all agents
- Sensitive to hyperparameter settings, particularly exploration parameters

Sources: [MultiAgentDeepDeterministicPolicyGradient/readme.md:1-26](), [MultiAgentDeepDeterministicPolicyGradient/models.py:103-340]()

---

# Page: Advanced Techniques

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml)
- [readme.md](readme.md)

</details>



This page provides an overview of advanced techniques implemented across multiple reinforcement learning algorithms in the repository. These techniques address common challenges in reinforcement learning such as sample efficiency, training stability, exploration-exploitation tradeoff, and learning in sparse reward environments.

For basic reinforcement learning concepts, see [Overview and Key Concepts](#1). For algorithm-specific implementations, refer to the respective algorithm pages ([Value-Based Methods](#2), [Policy-Based Methods](#3), [Actor-Critic Methods](#4), or [Multi-Agent Methods](#5)).

## Experience Replay Techniques

Experience replay is a fundamental technique used to improve sample efficiency and stability in reinforcement learning by storing and reusing past experiences. The repository implements several variations of experience replay.

```mermaid
flowchart TD
    subgraph "Experience Replay Techniques"
        direction TB
        ER["Standard Experience Replay"]
        PER["Prioritized Experience Replay (PER)"]
        HER["Hindsight Experience Replay (HER)"]
    end

    subgraph "Base Implementations"
        DQN["DQN"] -.-> ER
        DDPG["DDPG"] -.-> ER
        SAC["SAC"] -.-> ER
    end

    subgraph "With PER"
        DQNPER["DQN with PER"] -.-> PER
        TD3PER["TD3 with PER"] -.-> PER
        SACPER["SAC with PER"] -.-> PER
    end

    subgraph "With HER"
        TD3HER["TD3 with HER"] -.-> HER
    end

    PER --> |"Higher priority to\nunexpected transitions"| ER
    HER --> |"Generates additional\ngoals retrospectively"| ER
```

Sources: [readme.md:328-334](), [readme.md:503-520]()

### Standard Experience Replay

Standard experience replay stores transitions (state, action, reward, next_state) in a buffer and randomly samples batches for training, breaking temporal correlations in the data and improving sample efficiency.

```mermaid
flowchart LR
    subgraph "Experience Replay Implementation"
        direction TB
        S1["Sample Experience"] --> |"(s_t, a_t, r_t, s_t+1)"| Buffer["Replay Buffer"]
        Buffer --> |"Random Sampling"| Batch["Mini-batch"]
        Batch --> Train["Network Training"]
        Train --> Loss["Update Networks"]
    end
```

In the repository, the standard experience replay is implemented as a fixed-size buffer that stores transitions and samples them uniformly:

1. Transitions are added to the buffer, potentially overwriting old experiences when the buffer is full
2. During training, mini-batches are sampled randomly from the buffer
3. These samples are used to compute the loss and update the networks

This technique is used in multiple algorithms including DQN, DDPG, and SAC.

Sources: [readme.md:414-419]()

### Prioritized Experience Replay (PER)

Prioritized Experience Replay improves upon standard experience replay by sampling transitions with higher priority based on their TD error magnitude, focusing learning on the most informative experiences.

```mermaid
flowchart TD
    subgraph "Prioritized Experience Replay"
        direction TB
        Store["Store Transition"] --> Buffer["PER Buffer"]
        Buffer --> |"Priority Based\nSampling"| Batch["Mini-batch"]
        Batch --> Train["Train Networks"]
        Train --> |"TD Errors"| Update["Update Priorities"]
        Update --> Buffer
    end
```

Key aspects of the PER implementation:

1. **Priority Assignment**: Transitions are assigned priorities proportional to their TD error: `p_t ∝ |δ_t| + ε`
2. **Sampling**: Higher priority transitions are sampled more frequently
3. **Importance Sampling**: To correct for the sampling bias, learning rates are adjusted using importance sampling weights: `γ ← γ · (n·p_t)^-β`
4. **New Experience**: New experiences that haven't been learned from yet are assigned maximum priority

PER is implemented for several algorithms including DQN, TD3, and SAC, providing significant performance improvements over standard experience replay.

Sources: [readme.md:503-520]()

### Hindsight Experience Replay (HER)

Hindsight Experience Replay addresses the challenge of learning in sparse reward environments by retrospectively reinterpreting experiences with different goals.

```mermaid
flowchart LR
    subgraph "Hindsight Experience Replay"
        direction TB
        Episode["Episode with\nUnachieved Goal g"] --> Split["Split into Transitions"]
        Split --> Original["Original Transitions\n(s, a, r, s', g)"]
        Split --> Modified["Modified Transitions\n(s, a, r', s', g')"]
        Original --> Buffer["Replay Buffer"]
        Modified --> |"Replace goal with\nachieved state"| Buffer
        Buffer --> |"Sample"| Train["Train Networks"]
    end

    class Modified,Original,Buffer emphasis
```

HER works by:

1. Storing transitions with the original goal
2. Creating additional transitions by substituting the original goal with achieved states
3. Treating these as successful experiences for the substitute goals
4. Adding both types of transitions to the replay buffer

The repository implements HER with TD3, particularly useful for robotics and manipulation tasks where rewards are sparse.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml:1-21]()

## Network Architecture Techniques

Advanced network architectures help address specific challenges in reinforcement learning, such as overestimation bias and the difficulty of learning both state values and action advantages.

```mermaid
flowchart TD
    subgraph "Network Architecture Techniques"
        DN["Dueling Networks"] 
        TN["Twin Networks (TD3)"]
        FQT["Fixed Q-Targets"]
    end

    subgraph "Implementation"
        DQN["DQN"] -.-> FQT
        DDQN["Double DQN"] -.-> FQT
        DuelingDQN["Dueling DQN"] -.-> DN
        TD3["TD3"] -.-> TN
        TD3 -.-> FQT
    end

    DN --> |"Separate value\nand advantage"| DQ["Improved Value Estimation"]
    TN --> |"Reduce overestimation"| OB["Overestimation Bias Mitigation"]
    FQT --> |"Stabilize\ntraining"| TS["Training Stability"]
```

Sources: [readme.md:383-398](), [readme.md:430-455]()

### Dueling Networks

Dueling networks decompose the Q-function into two separate components: a state value function and an advantage function, allowing more efficient learning.

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        Input["Input State"] --> Features["Feature Extraction Layers"]
        Features --> ValueStream["Value Stream\n(State Value)"]
        Features --> AdvStream["Advantage Stream\n(Action Advantages)"]
        ValueStream --> Combine["Combination Layer"]
        AdvStream --> Combine
        Combine --> Output["Q(s,a) Values"]
    end
```

The key equation for the dueling architecture is:
```
Q(s,a) = V(s) + A(s,a) - mean(A(s,:))
```

Where:
- `V(s)` is the state value function
- `A(s,a)` is the advantage function
- Subtracting the mean of advantages helps with identifiability

This architecture is particularly useful in states where actions don't affect the environment significantly, as it can learn the state value independently from the specific actions.

Sources: [readme.md:430-486]()

### Twin Delayed DDPG (TD3)

TD3 addresses the overestimation bias problem in actor-critic methods by using twin critics and delayed policy updates.

```mermaid
flowchart LR
    subgraph "TD3 Architecture"
        direction TB
        Actor["Actor Network"] --> |"Actions"| Critic1["Critic Network 1"]
        Actor --> |"Actions"| Critic2["Critic Network 2"]
        Critic1 & Critic2 --> |"Min Q-value"| PL["Policy Learning"]
        PL --> |"Delayed Updates"| Actor
        
        TargetActor["Target Actor"] -.-> |"Soft Update"| Actor
        TargetCritic1["Target Critic 1"] -.-> |"Soft Update"| Critic1
        TargetCritic2["Target Critic 2"] -.-> |"Soft Update"| Critic2
    end
```

Key techniques in TD3:

1. **Twin Critics**: Two separate critic networks estimate Q-values, and the minimum is used to prevent overestimation
2. **Delayed Policy Updates**: The policy network is updated less frequently than the critics (every 2 steps by default)
3. **Target Policy Smoothing**: Adding noise to actions when computing the target Q-values, acting as a regularizer
4. **Soft Parameter Updates**: Using exponential moving average for target network updates

TD3 can be combined with both PER and HER for additional performance improvements in various environments.

Sources: [readme.md:333-398]()

### Fixed Q-Targets

Fixed Q-targets stabilize training by using a separate target network for computing TD targets, which is updated less frequently or more slowly than the main network.

```mermaid
flowchart TD
    subgraph "Fixed Q-Targets Implementation"
        direction TB
        QNet["Q-Network\n(θ)"] --> |"Compute TD Error"| Loss["Loss Calculation"]
        TargetQNet["Target Q-Network\n(θ⁻)"] --> |"Compute TD Target"| Loss
        Loss --> |"Update θ"| QNet
        QNet -.-> |"Periodic/Soft\nUpdate"| TargetQNet
    end
```

This technique addresses the "moving target" problem in temporal difference learning:

1. The main network parameters (θ) are updated through gradient descent
2. The target network parameters (θ⁻) are either:
   - Copied from the main network periodically (hard update)
   - Slowly updated using exponential moving average (soft update): θ⁻ ← τθ⁻ + (1-τ)θ

Fixed Q-targets are implemented in various algorithms including DQN, DDPG, and TD3, and help prevent the "chasing a moving target" problem that can lead to instability and divergence.

Sources: [readme.md:362-377](), [readme.md:385-387]()

## Optimization Techniques

Advanced optimization techniques help ensure stable and efficient policy improvement in reinforcement learning.

```mermaid
flowchart TD
    subgraph "Optimization Techniques"
        IS["Importance Sampling"]
        TR["Trust Region Methods"]
        PO["Proximal Optimization"]
    end

    subgraph "Implementations"
        PER["PER"] -.-> IS
        TRPO["TRPO"] -.-> TR
        PPO["PPO"] -.-> PO
        DPPO["Distributed PPO"] -.-> PO
    end

    IS --> |"Correct sampling bias"| SB["Sampling Bias Correction"]
    TR --> |"Constrained\npolicy updates"| PS["Policy Stability"]
    PO --> |"Clipped\nobjective function"| PS
```

Sources: [readme.md:568-570](), [ProximalPolicyOptimization(PPO)/readme.md:20-68]()

### Trust Region Methods

Trust region methods constrain policy updates to ensure that the new policy doesn't deviate too much from the old one, providing more stable learning.

```mermaid
flowchart LR
    subgraph "Trust Region Policy Optimization"
        direction TB
        Data["Collect Data\nwith Policy πθold"] --> Advantage["Compute\nAdvantages"]
        Advantage --> Constraint["Apply Trust Region\nConstraint KL(πθ || πθold) ≤ δ"]
        Constraint --> Update["Update Policy\nto θnew"]
        Update --> Data
    end
```

The key idea is to maximize the expected return while keeping the KL divergence between the new and old policies within a specified bound. This prevents destructively large policy updates that could lead to performance collapse.

TRPO formalizes this as a constrained optimization problem:
```
maximize J(θ) subject to KL(πθold || πθ) ≤ δ
```

Where J(θ) is the expected return and δ is the constraint threshold.

Sources: [ProximalPolicyOptimization(PPO)/readme.md:31-46](), [ProximalPolicyOptimization(PPO)/readme.md:46-56]()

### Proximal Policy Optimization (PPO)

PPO simplifies trust region methods by using a clipped objective function instead of a hard constraint, making it more computationally efficient while maintaining stability.

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        direction TB
        Collect["Collect Trajectories\nwith πθold"] --> Advantage["Compute Advantages"]
        Advantage --> Objective["Compute Clipped\nSurrogate Objective"]
        Objective --> Update["Update Policy\nusing SGD"]
        Update --> Collect
    end
```

The clipped surrogate objective in PPO is:
```
L(θ) = E[min(r(θ)A, clip(r(θ), 1-ε, 1+ε)A)]
```

Where:
- r(θ) = πθ(a|s) / πθold(a|s) is the probability ratio
- A is the advantage estimate
- ε is the clipping parameter (typically 0.1 or 0.2)

This objective function encourages small policy updates when the advantage is positive, while discouraging large policy changes that could lead to performance collapse. PPO is widely used due to its simplicity and effectiveness.

Sources: [ProximalPolicyOptimization(PPO)/readme.md:20-25](), [ProximalPolicyOptimization(PPO)/readme.md:54-56]()

### Importance Sampling

Importance sampling enables off-policy learning by correcting for the distribution mismatch between the behavior policy (used to collect data) and the target policy (being learned).

```mermaid
flowchart TD
    subgraph "Importance Sampling in RL"
        direction TB
        BehaviorPolicy["Behavior Policy πb"] --> |"Generate\nExperiences"| Data["Experience Data"]
        Data --> |"Weight by\nImportance Ratio"| WeightedData["Weighted Experiences"]
        WeightedData --> |"Update"| TargetPolicy["Target Policy πθ"]
    end
    
    subgraph "In PER Implementation" 
        TD["TD Error δ"] --> |"Priority\nAssignment"| Priority["p_t ∝ |δ_t| + ε"]
        Priority --> |"Non-uniform\nSampling"| IS["Importance Sampling\nCorrection"]
        IS --> |"Scale Learning Rate\nγ ← γ · (n·p_t)^-β"| Update["Network Update"]
    end
```

In the repository, importance sampling is used in:

1. **Prioritized Experience Replay**: To correct for the bias introduced by non-uniform sampling based on TD error magnitude
2. **PPO**: To enable learning from trajectories collected with an old policy while updating a new policy
3. **Off-policy algorithms**: To estimate the expected value of returns under one policy when samples come from another policy

The basic formula for importance sampling is:
```
E_πθ[f(x)] = E_πb[f(x) · πθ(x)/πb(x)]
```

Where πθ is the target policy and πb is the behavior policy.

Sources: [ProximalPolicyOptimization(PPO)/readme.md:25-30](), [readme.md:515-517]()

## Integration of Advanced Techniques

Many algorithms in the repository combine multiple advanced techniques to achieve better performance. The following diagram illustrates how these techniques are integrated across different algorithms.

```mermaid
flowchart LR
    subgraph "Advanced Techniques Integration"
        direction TB
        ER["Experience Replay"]
        PER["Prioritized Experience Replay"]
        HER["Hindsight Experience Replay"]
        DN["Dueling Networks"]
        TN["Twin Networks"]
        FQT["Fixed Q-Targets"]
        IS["Importance Sampling"]
        PO["Proximal Optimization"]
    end

    subgraph "Value-Based"
        DQN["DQN"] -.-> ER & FQT
        DQNPER["DQN with PER"] -.-> PER & FQT
        DuelingDQN["Dueling DQN"] -.-> DN & ER & FQT
    end

    subgraph "Policy-Based"
        PPO["PPO"] -.-> PO
        TRPO["TRPO"] -.-> IS
    end

    subgraph "Actor-Critic"
        DDPG["DDPG"] -.-> ER & FQT
        TD3["TD3"] -.-> TN & ER & FQT
        TD3PER["TD3 with PER"] -.-> TN & PER & FQT
        TD3HER["TD3 with HER"] -.-> TN & HER & FQT
        SAC["SAC"] -.-> ER & FQT
        SACPER["SAC with PER"] -.-> PER & FQT
    end
```

Sources: [readme.md:15-39]()

## Practical Implementation Considerations

When implementing these advanced techniques, several considerations are important for optimal performance:

### Hyperparameter Selection

Different techniques require careful tuning of specific hyperparameters:

| Technique | Key Hyperparameters | Typical Values |
|-----------|---------------------|----------------|
| PER | Priority exponent (α) | 0.6 |
| PER | Importance sampling exponent (β) | 0.4 → 1.0 |
| HER | Future goal selection strategy | 'future' |
| TD3 | Policy noise | 0.2 |
| TD3 | Noise clip | 0.5 |
| TD3 | Policy update frequency | 2 |
| PPO | Clipping parameter (ε) | 0.1-0.2 |
| Soft Updates | Soft update rate (τ) | 0.01-0.001 |

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml:1-21](), [readme.md:376-377]()

### Combining Multiple Techniques

When combining techniques, consider potential interactions:

1. **PER with HER**: When using both, ensure that the priority mechanism accounts for the artificial goals created by HER
2. **Twin Networks with Soft Updates**: When using twin critics (as in TD3), both critic networks and their targets need soft updates
3. **Dueling Architecture with PER**: The advantage computation may affect the TD error distribution, which in turn affects priorities

### Computational Efficiency

Advanced techniques often introduce additional computational overhead:

- PER requires an efficient data structure for priority-based sampling (often implemented as a sum tree)
- HER increases the number of transitions stored and processed
- Twin networks double the number of critic networks to maintain
- Trust region methods require computing policy divergence metrics

Efficient implementations should balance the performance gains against the computational costs of these techniques.

Sources: [readme.md:419-420]()

## Conclusion

The advanced techniques described in this page form the foundation for modern reinforcement learning algorithms. By addressing key challenges such as sample efficiency, training stability, and learning in sparse reward environments, these techniques enable more effective learning across a wide range of environments and tasks.

The repository implements these techniques in a modular way, allowing them to be combined and adapted to specific requirements. Understanding these techniques and how they interact is crucial for developing effective reinforcement learning solutions.

For practical usage of these techniques in training and testing, see [Implementation and Usage Guide](#7).

---

# Page: Hindsight Experience Replay (HER)

# Hindsight Experience Replay (HER)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md](TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md)

</details>



## Purpose and Scope

Hindsight Experience Replay (HER) is an advanced reinforcement learning technique implemented in this repository to address the challenge of learning in environments with sparse or binary rewards. This document explains how HER works, its implementation within the TD3 algorithm framework, and how it can be used to significantly improve learning efficiency in environments where successful outcomes are rare.

HER is particularly valuable for goal-oriented tasks where standard reinforcement learning methods struggle due to infrequent positive rewards. For information about other experience replay variations, see [Experience Replay Variations](#6.2).

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:42-83]()

## Core Concept

The fundamental insight of HER is remarkably simple yet powerful: even failed attempts contain valuable information when viewed from a different perspective. When an agent fails to reach its intended goal, HER retrospectively considers what goal the agent's actions *would have* achieved, and treats the episode as a success for that alternative goal.

### Key Problem: Sparse Rewards

In many reinforcement learning environments, especially those with precise goals, the reward signal is sparse:
- An agent receives a positive reward (typically 0) *only* when it achieves the exact goal
- Otherwise, it receives a negative reward (typically -1)
- This creates a needle-in-a-haystack learning problem where most experiences provide limited useful learning signal

### HER Solution

HER addresses sparse rewards by transforming failed experiences into successful ones through goal substitution:

```mermaid
flowchart LR
    subgraph "Standard Experience"
        A["Original Episode:
        Goal G not achieved"]
        A --> B["Store transitions:
        (s, a, r=-1, s', G)"]
        B --> C["Limited learning
        from failures"]
    end
    
    subgraph "HER Enhancement"
        D["Same Failed Episode"]
        D --> E["Substitute achieved state
        as alternative goal G'"]
        E --> F["Store additional transitions:
        (s, a, r=0, s', G')"]
        F --> G["Learn from 'success'
        for goal G'"]
    end
```

Diagram: HER Concept Flow

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:48-77]()

## Implementation Architecture

In this repository, HER is implemented specifically for the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm. The implementation follows these key principles:

```mermaid
flowchart TD
    subgraph "HER-Enhanced Experience Replay"
        A["Environment Interaction"] --> B["Collect Episode Trajectory"]
        B --> C["Store Original Transitions
        (s, a, r, s', goal)"]
        B --> D["Generate Alternative Goals
        from Achieved States"]
        D --> E["Create Virtual Transitions
        (s, a, r', s', goal')"]
        C & E --> F["Enhanced Replay Buffer"]
        F --> G["TD3 Learning Algorithm"]
        G --> A
    end
```

Diagram: HER Integration with TD3

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:42-83]()

## Key Components

### 1. Goal-Conditioned Reinforcement Learning

HER operates within the framework of goal-conditioned reinforcement learning, where:
- States are augmented with goal information
- Rewards are computed based on whether the goal is achieved
- Policies and value functions learn to map state-goal pairs to actions/values

### 2. Goal Relabeling Strategies

The repository implements HER with a focus on the Pendulum environment, with several potential goal relabeling strategies:

```mermaid
flowchart LR
    subgraph "Goal Relabeling Strategies"
        A["Episode Trajectory"]
        A --> B["Final State Strategy"]
        A --> C["Future State Strategy"]
        A --> D["Random State Strategy"]
        B & C & D --> E["Enhanced Experience
        Replay Buffer"]
    end
```

Diagram: Goal Relabeling Strategies in HER

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:48-77]()

### 3. Integration with TD3

The HER implementation is specifically designed to work with TD3, which itself has several key components:

| Component | Role in TD3+HER |
|-----------|----------------|
| Twin Critics | Mitigate overestimation bias in Q-value estimation |
| Delayed Policy Updates | Stabilize training by updating the actor less frequently |
| Target Networks | Improve stability with soft updates to target networks |
| Experience Replay | Store and sample transitions, enhanced with HER |
| Noise Addition | Add exploration noise during training |

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:9-13](), [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml:1-21]()

## Implementation Details

The TD3 with HER implementation in this repository is configured with the following key parameters:

```mermaid
classDiagram
    class "TD3withHER Configuration" {
        +hidden_size: 256
        +lr_a: 4.0e-4 (Actor learning rate)
        +lr_c: 4.0e-4 (Critic learning rate)
        +reward_decay: 0.99 (Discount factor)
        +buffer_size: 100000
        +batch_size: 8192
        +tau: 0.01 (Soft update rate)
        +action_noise: 0.1
        +policy_noise: 0.2
        +noise_clip: 0.5
        +update_policy_interval: 2
    }
```

Diagram: TD3 with HER Configuration Parameters

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3withHER/settings.yaml:1-21]()

### Environment-Specific Implementation

It's important to note that the HER implementation in this repository is specifically designed for the Pendulum-v1 environment. As mentioned in the documentation:

> "只适用于 pendulum 环境"  
> "因为它的 goal 计算和 reward 计算是因环境而异的，没有统一的解决方案"

This translates to: "Only applicable to the pendulum environment" and "Because goal calculation and reward computation vary by environment, there is no unified solution."

The implementation requires:
1. A clear definition of what constitutes a goal
2. A way to compute rewards based on goals
3. A method to determine when a goal is achieved

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:43-47]()

## Training Process with HER

The training process with HER follows these steps:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant ReplayBuffer
    participant HER as "HER Processor"
    participant TD3 as "TD3 Algorithm"
    
    Agent->>Environment: Take action a_t
    Environment->>Agent: Return s_t+1, r_t
    Agent->>ReplayBuffer: Store (s_t, a_t, r_t, s_t+1, g)
    Agent->>HER: Process episode for goal relabeling
    HER->>ReplayBuffer: Add virtual transitions with alternative goals
    Agent->>ReplayBuffer: Sample batch of transitions
    ReplayBuffer->>TD3: Provide batch for learning
    TD3->>Agent: Update policy and value functions
```

Diagram: HER Training Process

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:48-77]()

## Empirical Results

The repository includes empirical results showing the performance of TD3 with HER. According to the documentation, HER helps improve learning in the Pendulum environment by transforming the sparse reward problem into a more learnable form.

The results are visualized in the file `WithHER.png` which demonstrates the learning curve for the Pendulum environment using TD3 with HER.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:79-82]()

## Limitations and Considerations

While HER is a powerful technique, it has several limitations that should be considered:

1. **Clear Goal Definition Required**: HER requires a clear definition of what constitutes a goal, which may not always be available.

2. **Reward Function Knowledge**: It assumes knowledge of how to compute rewards based on states and goals.

3. **State Modifiability**: It assumes that states can be modified to incorporate goal information.

4. **Environment Specificity**: In this repository, the implementation is specifically tailored to the Pendulum environment and would require adaptation for other environments.

5. **Computational Overhead**: Adding virtual transitions increases the computational requirements for training.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:53-57]()

## Off-Policy Compatibility

A notable strength of HER is its compatibility with all off-policy reinforcement learning algorithms, not just TD3. As noted in the documentation:

> "...可以运用于**_所有 OFF policy 算法中_**"

This translates to "...can be applied to **_all OFF policy algorithms_**"

This makes HER a versatile technique that could potentially be integrated with other algorithms in the repository such as DQN, DDPG, and SAC.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:65]()

## Conclusion

Hindsight Experience Replay represents an important advancement in reinforcement learning, particularly for dealing with sparse reward environments. By transforming failed experiences into successful ones for alternative goals, HER significantly improves sample efficiency and enables learning in environments where standard approaches struggle.

In this repository, HER is implemented specifically for the TD3 algorithm and the Pendulum environment, demonstrating its effectiveness in enhancing learning in this context.

---

# Page: Experience Replay Variations

# Experience Replay Variations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md](ActorCriticwithExperienceReplay(ACER)/acer-github/LICENSE.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/README.md](ActorCriticwithExperienceReplay(ACER)/acer-github/README.md)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py](ActorCriticwithExperienceReplay(ACER)/acer-github/brain.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py](ActorCriticwithExperienceReplay(ACER)/acer-github/ornstein_uhlenbeck.py)
- [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py](ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py)
- [ActorCriticwithExperienceReplay(ACER)/readme.md](ActorCriticwithExperienceReplay(ACER)/readme.md)
- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/predict.py)
- [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py](SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py)

</details>



This document provides an in-depth explanation of the different experience replay mechanisms implemented in the ReinforcementLearning repository. Experience replay is a technique used to improve sample efficiency and training stability by storing and reusing past experiences. This page compares various replay buffer implementations, their data structures, and their integration with different algorithms.

For information about Hindsight Experience Replay (HER), which is a specialized form of experience replay, see [Hindsight Experience Replay (HER)](#6.1).

## Basic Concept of Experience Replay

Experience replay stores transitions (state, action, reward, next state) in a buffer and samples them during training. This technique breaks the temporal correlation between consecutive samples, reduces variance in updates, and increases data efficiency by allowing multiple uses of each experience.

```mermaid
flowchart LR
    subgraph "Experience Replay Process"
        direction LR
        Agent("Agent")
        Env("Environment")
        Buffer("Replay Buffer")
        
        Agent --"Takes action"--> Env
        Env --"Returns (s, a, r, s')"---> Agent
        Agent --"Stores transition"---> Buffer
        Buffer --"Samples batch"--> Agent
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:1-39]()

## Types of Experience Replay

The repository implements three main variants of experience replay:

1. Standard Experience Replay
2. Prioritized Experience Replay (PER)
3. Trajectory-based Experience Replay

```mermaid
classDiagram
    class "Experience Replay" {
        <<interface>>
        store_transition()
        sample_buffer()
    }
    
    class "Standard Replay Buffer" {
        mem_size
        mem_cntr
        state_memory[]
        action_memory[]
        reward_memory[]
        terminal_memory[]
        store_transition()
        sample_buffer()
    }
    
    class "Prioritized Replay Buffer" {
        SumTree tree
        alpha
        beta
        epsilon
        store_transition()
        sample_buffer()
        batch_update()
    }
    
    class "Trajectory Replay Buffer" {
        episodes[][]
        add()
        sample()
        extend()
    }
    
    "Experience Replay" <|-- "Standard Replay Buffer"
    "Experience Replay" <|-- "Prioritized Replay Buffer"
    "Experience Replay" <|-- "Trajectory Replay Buffer"
```

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:6-179](), [DuelingDQN/models.py:12-116](), [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99]()

## Standard Experience Replay

The standard replay buffer uniformly samples stored transitions, providing the most basic form of experience replay.

### Implementation Details

The `ReplayBuffer` class maintains fixed-size arrays to store states, actions, rewards, next states, and terminal flags. New transitions overwrite the oldest ones when the buffer is full.

```mermaid
flowchart TD
    subgraph "Standard Replay Buffer"
        Store["store_transition(state, action, reward, state_, done)"]
        Sample["sample_buffer(batch_size)"]
        Arrays["Fixed-size Arrays:
        - state_memory
        - action_memory
        - reward_memory
        - new_state_memory
        - terminal_memory"]
        
        Store --> Arrays
        Arrays --> Sample
    end
```

**Key operations:**
- `store_transition`: Adds a new transition to the buffer
- `sample_buffer`: Uniformly samples a batch of transitions

Sources: [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:6-39]()

## Prioritized Experience Replay (PER)

PER enhances standard experience replay by sampling transitions based on their TD-error magnitude, focusing on experiences with higher learning potential.

### SumTree Data Structure

Both PER implementations use a SumTree for efficient priority-based sampling. This binary tree stores priorities in leaf nodes and sums of child priorities in internal nodes.

```mermaid
flowchart TD
    subgraph "SumTree Structure"
        R["Root Node (Sum of all priorities)"]
        I1["Internal Node (Sum of left subtree)"]
        I2["Internal Node (Sum of right subtree)"]
        L1["Leaf: Priority for Transition 1"]
        L2["Leaf: Priority for Transition 2"]
        L3["Leaf: Priority for Transition 3"]
        L4["Leaf: Priority for Transition 4"]
        
        R --> I1
        R --> I2
        I1 --> L1
        I1 --> L2
        I2 --> L3
        I2 --> L4
    end
```

### Sampling Process

PER sampling works by:
1. Dividing the total priority into segments
2. Sampling a value within each segment
3. Retrieving the corresponding transition
4. Computing importance sampling weights to correct for sampling bias

### Implementation Variants

There are two PER implementations in the repository:

1. `MEMORY_BUFFER_PER` in DuelingDQN:
   - Uses alpha to control prioritization
   - Applies importance sampling with adaptive beta
   - Clips errors to prevent outliers from dominating

2. `ProritizedExperienceReplay` in SAC:
   - Similar structure but adapted for continuous action spaces
   - Has parameters for prioritization (alpha), bias correction (beta), and clipping

```mermaid
flowchart TB
    subgraph "PER Components"
        direction TB
        Transition["New Transition"]
        
        subgraph "Storage"
            Store["store_transition()"]
            SumTree["SumTree Data Structure"]
        end
        
        subgraph "Sampling"
            Sample["sample_buffer()"]
            ISWeights["Importance Sampling Weights"]
        end
        
        subgraph "Update"
            Error["TD Errors"]
            UpdatePriority["batch_update()"]
        end
        
        Transition --> Store
        Store --> SumTree
        SumTree --> Sample
        Sample --> ISWeights
        Error --> UpdatePriority
        UpdatePriority --> SumTree
    end
```

Sources: [DuelingDQN/models.py:12-116](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/memory.py:41-179]()

## Trajectory-based Experience Replay

Unlike the transition-based buffers above, trajectory replay stores and samples entire sequences of transitions, which is particularly important for algorithms like ACER.

### Implementation Details

The `ReplayBuffer` class in ACER:
- Stores episodes as lists of transitions in a deque
- Samples trajectories by randomly selecting episodes and windows within those episodes
- Provides methods to handle padding for unequal trajectory lengths

```mermaid
flowchart TD
    subgraph "Trajectory Replay Buffer"
        Episodes["episodes (deque of transition lists)"]
        Add["add(transition)"]
        Sample["sample(batch_size, window_length)"]
        Extend["extend(transition)"]
        
        Add --> Episodes
        Episodes --> Sample
        Episodes --> Extend
    end
```

**Key operations:**
- `add`: Adds a transition to the current episode or starts a new episode
- `sample`: Returns a batch of trajectory segments
- `extend`: Generates a zero-reward transition to extend a terminal trajectory

Sources: [ActorCriticwithExperienceReplay(ACER)/acer-github/replay_memory.py:10-99](), [ActorCriticwithExperienceReplay(ACER)/readme.md:1-56]()

## Algorithm Integration

Different RL algorithms in the repository integrate with specific experience replay variations:

| Algorithm | Experience Replay Type | Rationale |
|-----------|------------------------|-----------|
| DQN, Double DQN | Standard | Basic off-policy learning |
| Dueling DQN | Prioritized | Focuses on transitions with higher error |
| SAC | Both Standard and Prioritized | More efficient learning with PER variant |
| ACER | Trajectory-based | Needs trajectory information for off-policy corrections |

```mermaid
flowchart LR
    ER["Experience Replay"]
    PER["Prioritized Experience Replay"]
    TER["Trajectory Experience Replay"]
    
    DQN["DQN"]
    DuelingDQN["Dueling DQN"]
    SAC["SAC"]
    SAC_PER["SAC with PER"]
    ACER["ACER"]
    
    ER --> DQN
    ER --> SAC
    PER --> DuelingDQN
    PER --> SAC_PER
    TER --> ACER
```

Sources: [DuelingDQN/readme.md:1-21](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/train.py:1-51](), [ActorCriticwithExperienceReplay(ACER)/readme.md:1-56]()

## Challenges and Solutions

### ACER Off-Policy Correction

ACER faces a particular challenge with experience replay since policy gradient methods are typically on-policy. The implementation uses:

1. Importance sampling to correct for the off-policy distribution
2. Truncated importance weights to reduce variance
3. Retrace Q-value estimation
4. Trust region policy optimization for stable learning

```mermaid
flowchart TB
    subgraph "ACER Off-Policy Correction"
        Traj["Sampled Trajectories"]
        IS["Importance Sampling Ratio π_current/π_old"]
        Trunc["Truncated Importance Weights"]
        Retrace["Retrace Q Estimation"]
        TRPO["Trust Region Policy Optimization"]
        Update["Policy Update"]
        
        Traj --> IS
        IS --> Trunc
        Trunc --> Retrace
        Retrace --> Update
        TRPO --> Update
    end
```

Sources: [ActorCriticwithExperienceReplay(ACER)/readme.md:1-56]()

## Technical Comparison

| Experience Replay Type | Advantages | Disadvantages | Implementation Complexity |
|-----------------------|------------|---------------|---------------------------|
| Standard | Simple, efficient memory usage | Uniform sampling ignores transition importance | Low |
| Prioritized | More efficient learning, focuses on challenging transitions | Requires additional data structure, introduces bias | Medium |
| Trajectory-based | Preserves temporal sequences, enables learning from multi-step returns | Higher memory overhead, more complex sampling | High |

## Code Integration with Agent Classes

Experience replay buffers are typically instantiated within agent classes and accessed during the learning process.

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Buffer as "Replay Buffer"
    participant Network as "Neural Network"
    
    Agent->>Env: action = choose_action(state)
    Env->>Agent: next_state, reward, done = step(action)
    Agent->>Buffer: store_transition(state, action, reward, next_state, done)
    
    loop Learning Process
        Agent->>Buffer: batch = sample_buffer()
        Agent->>Network: loss = compute_loss(batch)
        Network->>Network: backpropagation()
        
        alt Prioritized Replay
            Agent->>Buffer: batch_update(indices, errors)
        end
    end
```

Sources: [DuelingDQN/models.py:151-242](), [SoftActorCritic(SAC)/SoftActorCriticWithPrioritizedExperienceReplay/models.py:143-479]()

## Conclusion

Experience replay is a fundamental technique in modern reinforcement learning algorithms. The repository implements several variations, each with their own strengths and suitable for different algorithm types. Understanding these variations helps in selecting the appropriate replay mechanism for specific reinforcement learning tasks and algorithms.

---

# Page: Implementation and Usage Guide

# Implementation and Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ProximalPolicyOptimization(PPO)/LunarLander.png](ProximalPolicyOptimization(PPO)/LunarLander.png)
- [ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png](ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml](ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py](ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py](ProximalPolicyOptimization(PPO)/PPOGitHub/model.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py](ProximalPolicyOptimization(PPO)/PPOGitHub/test.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py](ProximalPolicyOptimization(PPO)/PPOGitHub/train.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py](ProximalPolicyOptimization(PPO)/PPOMedium/model.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py](ProximalPolicyOptimization(PPO)/PPOMedium/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py](ProximalPolicyOptimization(PPO)/PPOMedium/train.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/memory.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py](TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py)

</details>



This guide provides practical instructions for implementing and using the reinforcement learning algorithms in the repository. It covers setting up environments, training models, and evaluating trained agents. For theoretical explanations of specific algorithms, please refer to their respective wiki pages, such as [Value-Based Methods](#2), [Policy-Based Methods](#3), or [Actor-Critic Methods](#4).

## General Implementation Workflow

The implementation workflow follows a standard pattern across all reinforcement learning algorithms in this repository:

```mermaid
flowchart TD
    Setup["Environment Setup"] --> Train["Model Training"]
    Train --> Evaluate["Testing & Evaluation"]
    
    subgraph "Environment Setup"
        EnvSelection["Select Environment"] --> EnvCreation["Create Environment Instance"]
        EnvCreation --> ConfigParams["Configure Training Parameters"]
    end
    
    subgraph "Model Training"
        AgentInit["Initialize Agent/Algorithm"] --> TrainingLoop["Execute Training Loop"]
        TrainingLoop --> SaveModel["Save Trained Model"]
        TrainingLoop --> LogMetrics["Log Performance Metrics"]
    end
    
    subgraph "Testing & Evaluation"
        LoadModel["Load Trained Model"] --> RunEpisodes["Run Test Episodes"]
        RunEpisodes --> RecordResults["Record Results"]
    end
```

Sources: 
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py]()
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py]()

## Code Structure and Components

The repository is organized around a common architecture where algorithms are implemented as Python classes with standardized interfaces:

```mermaid
flowchart TD
    Config["Configuration File/Parameters"] --> |"Load parameters"| Algorithm["Algorithm Class"]
    Env["Environment"] --> |"States, Rewards"| Algorithm
    Algorithm --> |"Actions"| Env
    
    subgraph "Algorithm Components"
        Actor["Actor Network"] <--> |"Update"| Algorithm
        Critic["Critic Network"] <--> |"Update"| Algorithm
        Memory["Experience Storage"] <--> |"Store/Sample"| Algorithm
    end
    
    Algorithm --> |"Save"| SavedModel["Trained Model Files (.pth)"]
    Algorithm --> |"Log"| TensorBoard["TensorBoard Logs"]
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py]()

## Environment Setup

### Creating Environments

Most implementations in this repository use OpenAI Gym environments. The environment creation process is standardized:

```python
import gym
env = gym.make("EnvironmentName")
```

Some implementations use helper functions to create environments:

```python
def make_env(env_name: str):
    env = gym.make(env_name)
    return env
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py:4-6]()
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:4-5]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:68]()

### Supported Environments

The repository supports various environments with different action spaces:

| Algorithm | Supported Environments | Action Space Type |
|-----------|------------------------|------------------|
| PPO       | LunarLander-v2, CartPole-v1, Pendulum-v1 | Discrete/Continuous |
| TD3       | LunarLanderContinuous-v2 | Continuous |

Sources:
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:13]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py:13]()
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:5]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml:1]()

## Training Models

### Configuration Parameters

Training configurations are typically specified either in YAML files or directly in Python scripts. Here are the common parameters across algorithms:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| learning_rate | Rate at which the model updates | 0.0001-0.001 |
| batch_size | Number of samples per update | 64-256 |
| hidden_dim | Size of hidden layers | 256 |
| gamma | Discount factor for future rewards | 0.95-0.99 |
| episodes/epochs | Number of episodes for training | 1000-5000 |
| buffer_size | Size of replay buffer (for off-policy algorithms) | 1000-1000000 |
| tau | Target network update rate (for TD3) | 0.001-0.05 |
| eps_clip | Clipping parameter for PPO | 0.1-0.3 |
| policy_delay | Frequency of policy updates in TD3 | 2 |

Sources:
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml]()
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:150-156]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/settings.yaml]()

### Example Configuration (PPO)

Below is an example configuration for PPO:

```yaml
device: cpu
state_dim: 8
action_dim: 4
hidden_dim: 256
lr_actor: 0.0003
lr_critic: 0.001
eps_clip: 0.2
buffer_size: 1000
entropy_weight: 0.01
epochs: 80
batch_mode: False
batch_size: 128
gamma: 0.99
lambda: 0.97
training_epochs: 1000000
max_episode_length: 200
update_interval: 1000
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml:1-27]()

### Training Process

The training process follows these steps across algorithms:

1. **Initialize the environment and agent**:
   ```python
   env = gym.make("EnvironmentName")
   agent = Algorithm(config)
   ```

2. **Start the training loop**:
   ```python
   agent.learn(epochs)  # Or agent.learn() if epochs are in config
   ```

3. **Save the trained model**:
   ```python
   agent.save_model("path/to/save/directory")
   ```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:4-8]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:5-15]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/train.py:5-14]()

### Algorithm-Specific Training Details

#### PPO Training

PPO training implements the proximal policy optimization algorithm with these key steps:

```mermaid
flowchart TD
    subgraph "PPO Training Process"
        direction TB
        Collect["Collect Experience"] --> Advantages["Compute Advantages"]
        Advantages --> PolicyUpdate["Update Policy Network"]
        PolicyUpdate --> ValueUpdate["Update Value Network"]
        ValueUpdate --> Collect
    end
```

Key implementation aspects:
- For each update iteration, collect a batch of trajectories
- Compute generalized advantage estimates
- Update the policy using the clipped surrogate objective
- Update the value function to better estimate state values

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-106]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:80-180]()

#### TD3 Training

TD3 training implements Twin Delayed DDPG with these key steps:

```mermaid
flowchart TD
    subgraph "TD3 Training Process"
        direction TB
        Collect["Collect Experience"] --> UpdateCritics["Update Twin Critics"]
        UpdateCritics --> DelayedPolicy["Delayed Policy Update"]
        DelayedPolicy --> SoftUpdate["Soft Update Target Networks"] 
        SoftUpdate --> Collect
    end
```

Key implementation aspects:
- Uses twin critics to reduce Q-value overestimation
- Adds noise to target actions for smoothing
- Delays policy updates (typically every 2 steps)
- Soft-updates target networks

Sources:
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:136-205]()

### Monitoring Training Progress

Training progress is logged using TensorboardX, allowing you to visualize:
- Rewards per episode
- Loss values for actor and critic networks
- Other algorithm-specific metrics

To view the logs, run TensorBoard pointing to the log directory:

```bash
tensorboard --logdir=path/to/logs
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:97-101]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:198-204]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:198-204]()

## Testing and Evaluation

### Loading Trained Models

To evaluate a trained model, you first need to load it:

```python
# Create model instance
actor = Actor(state_dim, action_dim, hidden_dim)
# Load saved parameters
actor.load_state_dict(torch.load("path/to/model.pth"))
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py:7-11]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py:14-15]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py:10-16]()

### Running Evaluation Episodes

Once the model is loaded, you can run evaluation episodes:

```python
for episode in range(num_episodes):
    observation = env.reset()
    done = False
    total_reward = 0
    
    while not done:
        env.render()  # Optional: visualize
        action = actor(torch.tensor(observation))
        observation, reward, done, _ = env.step(action)
        total_reward += reward
        
    print(f"Episode {episode}, Reward: {total_reward}")
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py:12-26]()
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/predict.py:17-34]()

### Example Test Script (PPO)

Here's a complete example of how to test a trained PPO model:

```python
# Load configuration
with open("config.yaml", 'r') as stream:
    config = yaml.load(stream, Loader=yaml.FullLoader)

# Create environment
env = make_env('CartPole-v1')

# Initialize algorithm
algo = PPOClip(config)

# Test the trained model
algo.test(env)
```

Sources:
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py:5-15]()

## Common Issues and Tips

### File Paths

When loading configurations or saved models, ensure you're using the correct path relative to your current working directory. Common issues arise from incorrect file paths.

### CUDA Availability

If you're using CUDA, make sure it's available and configured correctly:

```python
device = torch.device("cuda" if args["cuda"] and torch.cuda.is_available() else "cpu")
```

Sources:
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/TD3-OpenAISpinningup/models.py:78]()
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:83-84]()

### Saving and Ignoring Checkpoints

The repository is configured to ignore model checkpoints (`.pth` files) in version control. Make sure to extract and back up your trained models separately.

Sources:
- [.gitignore:4-5]()

### Appropriate Algorithm Selection

Choose the appropriate algorithm based on your environment:
- For discrete action spaces: PPO
- For continuous action spaces: PPO with continuous actions, TD3, SAC

## Conclusion

This guide covered the practical aspects of using the reinforcement learning implementations in this repository. For specific algorithm details, refer to their dedicated wiki pages. By following this guide, you should be able to set up environments, train models, and evaluate their performance.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MultiAgentDeepDeterministicPolicyGradient/config.yaml](MultiAgentDeepDeterministicPolicyGradient/config.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/memory.py](MultiAgentDeepDeterministicPolicyGradient/memory.py)
- [MultiAgentDeepDeterministicPolicyGradient/models.py](MultiAgentDeepDeterministicPolicyGradient/models.py)
- [MultiAgentDeepDeterministicPolicyGradient/predict.py](MultiAgentDeepDeterministicPolicyGradient/predict.py)
- [MultiAgentDeepDeterministicPolicyGradient/train.py](MultiAgentDeepDeterministicPolicyGradient/train.py)
- [MultiAgentDeepDeterministicPolicyGradient/utils.py](MultiAgentDeepDeterministicPolicyGradient/utils.py)
- [ProximalPolicyOptimization(PPO)/LunarLander.png](ProximalPolicyOptimization(PPO)/LunarLander.png)
- [ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png](ProximalPolicyOptimization(PPO)/LunarLanderContinuous.png)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml](ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py](ProximalPolicyOptimization(PPO)/PPOGitHub/train.py)

</details>



This page explains how to set up environments for training and testing reinforcement learning algorithms in the repository. Environment setup is a critical first step before using any algorithm implementation, as it establishes the interface between your agent and the simulation it will interact with.

For information about training models with these environments, see [Training Models](#7.2).

## Environment Types Overview

The repository supports both single-agent and multi-agent reinforcement learning environments. Most implementations rely on common environment interfaces that abstract the underlying mechanics while providing a consistent API for agents to interact with.

```mermaid
flowchart TD
    subgraph "Environment Types"
        SingleEnv["Single-Agent Environments"]
        MultiEnv["Multi-Agent Environments"]
    end
    
    subgraph "Single-Agent Interfaces"
        GymEnv["OpenAI Gym\n(gymnasium)"]
        CustomEnv["Custom Environments"]
    end
    
    subgraph "Multi-Agent Interfaces"
        MAEnv["MultiAgentEnv"]
        Scenarios["Scenarios"]
    end
    
    SingleEnv --- GymEnv
    SingleEnv --- CustomEnv
    MultiEnv --- MAEnv
    MAEnv --- Scenarios
    
    subgraph "Example Environments"
        LunarLander["LunarLander-v2"]
        SimpleTag["simple_tag"]
    end
    
    GymEnv --- LunarLander
    Scenarios --- SimpleTag
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35](), [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16]()

## Environment Interface

Environments in reinforcement learning provide a standardized interface for agents to:
1. Observe the current state
2. Take actions
3. Receive rewards
4. Transition to new states

This interface is consistent across different algorithms, though the specific environment implementation may vary.

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "Environment" as env
    
    Note over agent,env: Environment Initialization
    agent->>env: reset()
    env-->>agent: initial_observation
    
    loop Training Loop
        agent->>agent: select_action(observation)
        agent->>env: step(action)
        env-->>agent: next_observation, reward, done, info
        
        alt if done
            agent->>env: reset()
            env-->>agent: new_initial_observation
        end
    end
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:172-198](), [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34]()

## Single-Agent Environment Setup

Single-agent environments typically use the OpenAI Gym (now Gymnasium) interface. The repository includes implementations for various single-agent environments, such as `LunarLander-v2` used in the PPO implementation.

### Configuration Parameters

Single-agent environment configuration parameters are typically specified in a YAML file:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| state_dim | Dimension of the state space | 8 |
| action_dim | Dimension of the action space | 4 |
| max_episode_length | Maximum steps per episode | 200 |
| device | Hardware device for training | cpu |

### Environment Creation

To set up a single-agent environment, the code typically follows this pattern:

```mermaid
flowchart LR
    Config["Configuration File\n(config.yaml)"] --> LoadConfig["load_yaml()"]
    LoadConfig --> MakeEnv["make_env(env_name)"]
    MakeEnv --> Env["Environment Object"]
    Env --> Algorithm["RL Algorithm\n(e.g., PPO)"]
```

For example, in the PPO implementation, the environment is created using:

```
env = make_env('LunarLander-v2')
algo = PPOClip(config)
algo.learn(env)
```

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16](), [ProximalPolicyOptimization(PPO)/PPOGitHub/config.yaml:1-27]()

## Multi-Agent Environment Setup

Multi-agent environments are more complex as they involve multiple agents interacting within the same simulation. The repository uses a `MultiAgentEnv` class with various scenarios.

### MADDPG Environment Configuration

The MADDPG implementation includes a detailed environment setup process. Configuration parameters are specified in a YAML file:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| scenario_name | Name of the multi-agent scenario | simple_tag |
| max_episode_length | Maximum steps per episode | 100 |
| time_steps | Total time steps for training | 2000000 |
| num_advs | Number of adversarial agents | 1 |
| eval_episodes | Number of episodes for evaluation | 10 |
| eval_episodes_len | Maximum length of evaluation episodes | 100 |

### Multi-Agent Environment Creation Process

Creating a multi-agent environment involves loading a scenario and configuring the environment with the appropriate parameters:

```mermaid
flowchart TD
    Config["Configuration File\n(config.yaml)"] --> LoadConfig["load_cfg()"]
    LoadConfig --> MakeEnv["make_env(args)"]
    
    subgraph "make_env Function Flow"
        LoadScenario["scenarios.load(scenario_name)"] --> CreateWorld["scenario.make_world()"]
        CreateWorld --> CreateEnv["MultiAgentEnv(world, ...)"]
        CreateEnv --> ConfigureEnv["Configure Environment Parameters"]
    end
    
    MakeEnv --> LoadScenario
    ConfigureEnv --> EnvArgs["Enhanced args with env info"]
    
    EnvArgs --> MADDPG["MADDPG Agent"]
    CreateEnv --> MADDPG
```

The `make_env` function sets up the multi-agent environment and enhances the configuration with environment-specific information:

1. Loads the specified scenario
2. Creates the world using the scenario
3. Initializes the `MultiAgentEnv` with the world and scenario functions
4. Updates the configuration with environment-specific details:
   - `n_players`: Total number of players including adversaries
   - `n_agents`: Number of agents to control
   - `obs_shape`: Observation space dimensions for each agent
   - `action_shape`: Action space dimensions for each agent
   - `high_action`: Maximum action value

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35](), [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34](), [MultiAgentDeepDeterministicPolicyGradient/config.yaml:1-30]()

## Environment-Agent Integration

Once the environment is set up, it must be properly integrated with the agent. The agent needs to understand the environment's state and action spaces.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        Config["Configuration\n(YAML file)"]
        MakeEnv["Environment Creation\n(make_env)"]
        EnvObject["Environment Object"]
    end
    
    subgraph "Agent Creation"
        AgentInit["Agent Initialization\n(e.g., MADDPG)"]
        Networks["Neural Networks\n(Actor/Critic)"]
        Memory["Memory Buffer"]
    end
    
    subgraph "Environment Attributes"
        ObsSpace["observation_space"]
        ActSpace["action_space"]
        RewardFunc["reward()"]
        ResetFunc["reset_world()"]
        ObsFunc["observation()"]
    end
    
    Config --> MakeEnv
    MakeEnv --> EnvObject
    EnvObject --> ObsSpace
    EnvObject --> ActSpace
    EnvObject --> RewardFunc
    EnvObject --> ResetFunc
    EnvObject --> ObsFunc
    
    ObsSpace --> AgentInit
    ActSpace --> AgentInit
    EnvObject --> AgentInit
    
    AgentInit --> Networks
    AgentInit --> Memory
```

For MADDPG, the agent is initialized with environment information:

```
agent = MADDPG(
    args["noise_rate"],
    args["epsilon"],
    args["max_episode_length"],
    env,
    args["n_agents"],
    args["n_players"],
    args["save_dir"],
    args["action_shape"],
    args["obs_shape"],
    args["high_action"],
    ...
)
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/train.py:5-32](), [MultiAgentDeepDeterministicPolicyGradient/models.py:103-167]()

## Training Loop with Environments

The training loop is where the agent and environment interaction occurs. Each algorithm implements its training logic, but the basic pattern is consistent.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Memory
    participant NeuralNetworks
    
    Agent->>Environment: reset()
    Environment-->>Agent: initial_state
    
    loop for time_step in range(time_steps)
        Agent->>NeuralNetworks: select_action(state)
        NeuralNetworks-->>Agent: action
        Agent->>Environment: step(action)
        Environment-->>Agent: next_state, reward, done, info
        Agent->>Memory: store_transition(state, action, reward, next_state)
        
        alt buffer size > batch_size
            Agent->>Memory: sample(batch_size)
            Memory-->>Agent: transitions
            Agent->>NeuralNetworks: update_policy(transitions)
        end
        
        Note over Agent,Environment: Update exploration parameters
        
        alt evaluation interval reached
            Agent->>Agent: evaluate()
        end
    end
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:172-223]()

## Environment Monitoring and Logging

The repository includes mechanisms for monitoring and logging environment performance during training. This information is stored using TensorBoard logs.

| Item to Monitor | Description | Implemented By |
|-----------------|-------------|----------------|
| Rewards | Track rewards over training episodes | TensorBoard SummaryWriter |
| Episode Length | Track how long episodes last | Training loop tracking |
| Actor/Critic Loss | Track loss values during training | TensorBoard SummaryWriter |
| Evaluation Performance | Periodically evaluate agent performance | Evaluation function |

```python
self.writer.add_scalar("eval_reward", mean_reward, time_step)
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:221](), [MultiAgentDeepDeterministicPolicyGradient/models.py:170]()

## Custom Environment Integration

The repository architecture allows for integrating custom environments beyond the pre-implemented ones. To add a new environment:

1. Ensure it follows the appropriate interface (Gym/Gymnasium for single-agent, MultiAgentEnv for multi-agent)
2. Create a configuration file with the appropriate parameters
3. Implement a function to create and configure the environment
4. Update the agent initialization to handle the environment's observation and action spaces

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35](), [ProximalPolicyOptimization(PPO)/PPOGitHub/train.py:1-16]()

## Conclusion

Proper environment setup is crucial for successful reinforcement learning experiments. The repository provides flexible mechanisms for integrating various environments, both single and multi-agent. By following the patterns illustrated in this document, you can adapt existing environment configurations or integrate new environments for your reinforcement learning experiments.

---

# Page: Training Models

# Training Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py](ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py](ProximalPolicyOptimization(PPO)/PPOGitHub/model.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py](ProximalPolicyOptimization(PPO)/PPOGitHub/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py](ProximalPolicyOptimization(PPO)/PPOMedium/model.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py](ProximalPolicyOptimization(PPO)/PPOMedium/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py](ProximalPolicyOptimization(PPO)/PPOMedium/train.py)
- [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md](TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md)

</details>



This document provides a comprehensive guide on how to train reinforcement learning models using the implementations available in this repository. It covers the general training workflow, specific training procedures for different algorithms, and important configuration parameters.

For information about evaluating trained models, see [Testing and Evaluation](#7.3).

## General Training Workflow

The training process for reinforcement learning algorithms in this repository follows a common pattern, regardless of the specific algorithm being used.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        A["Initialize Environment"] --> B["Initialize Agent"]
        B --> C["Collect Experiences"]
        C --> D["Update Model Parameters"]
        D --> E["Save Model Checkpoint"]
        E --> F["Evaluate Performance"]
        F --> |"Continue Training"| C
        F --> |"Training Complete"| G["Final Model"]
    end
```

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-107](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:321-376]()

## Algorithm-Specific Training

### Training PPO Models

Proximal Policy Optimization (PPO) is implemented with two variants in this repository. The training procedure uses a clipped surrogate objective to optimize policy parameters.

```mermaid
flowchart TD
    subgraph "PPO Training Process"
        A["Rollout Collection"] --> B["Compute Rewards-to-Go"]
        B --> C["Compute Advantages"]
        C --> D["Normalize Advantages"]
        D --> E["Multiple Policy Update Iterations"]
        E --> F["Actor Loss Calculation"]
        F --> G["Critic Loss Calculation"]
        G --> H["Update Networks"]
        H --> I["Reset Buffers"]
        I --> A
    end
```

To train a PPO model, use the following approach:

```python
# PPO Medium implementation
from tensorboardX import SummaryWriter
import model
import gym

writer = SummaryWriter("./logs")
env = gym.make("Pendulum-v1")
ppo = model.PPO(env, writer)
ppo.learn(1500000)  # Train for 1.5M timesteps
ppo.save_model("./saved_models")
```

Key hyperparameters for PPO training:
- Learning rate (`lr`): Controls update step size
- Clip parameter (`clip`): Restricts policy updates (typically 0.2)
- Timesteps per batch: Number of environment steps before updating
- Number of updates per iteration: How many gradient steps per batch

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-107](), [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:1-8]()

### Training Distributed PPO Models

The repository also includes a more feature-rich PPO implementation that supports batch training and provides detailed configuration options.

```mermaid
graph TD
    subgraph "Configuration"
        config["Config File"] --> params["Training Parameters"]
    end
    
    subgraph "PPO Components"
        actor["Actor Network"]
        critic["Critic Network"]
        old_actor["Target Actor Network"]
        old_critic["Target Critic Network"]
        buffer["Rollout Buffer"]
    end
    
    subgraph "Training Loop"
        collect["Collect Experiences"] --> advantage["Calculate Advantages"]
        advantage --> batch["Generate Batches"]
        batch --> update["Update Networks"]
        update --> copy["Copy Parameters to Target Networks"]
    end
    
    params --> actor & critic
    actor --> old_actor
    critic --> old_critic
    collect --> buffer
    buffer --> batch
```

Key configuration options for the GitHub PPO implementation:
- Learning rates for actor and critic
- Update interval
- Entropy coefficient
- GAE parameters (gamma and lambda)
- Clip epsilon

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:80-320]()

## Experience Replay Techniques

The repository implements several advanced experience replay techniques that affect training performance.

```mermaid
flowchart LR
    subgraph "Experience Replay Types"
        A["Standard Experience\nReplay"] -->|"Weight transitions by\nTD error"| B["Prioritized Experience\nReplay (PER)"]
        A -->|"Use hindsight goals"| C["Hindsight Experience\nReplay (HER)"]
    end
    
    subgraph "Impact on Training"
        D["Training Speed"]
        E["Sample Efficiency"]
        F["Performance in\nSparse Reward Settings"]
    end
    
    B -->|"Improves"| E
    B -->|"Slows down by ~17%"| D
    C -->|"Greatly enhances"| F
```

### Prioritized Experience Replay (PER)

PER improves sample efficiency by prioritizing transitions with higher TD errors. According to benchmarks in the TD3 implementation, PER can slow down training by approximately 17% but may lead to better final performance.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:28-40]()

### Hindsight Experience Replay (HER)

HER is particularly useful for sparse reward environments. The implementation in this repository is environment-specific (currently adapted for Pendulum).

Key HER concepts:
- Uses failed attempts to learn from by changing the goal retrospectively
- Works with off-policy algorithms (TD3, SAC, etc.)
- Helps overcome the exploration challenge in sparse reward settings

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:42-78]()

## Parameter Tuning for Training

The effectiveness of training depends heavily on proper parameter tuning. The repository provides insights on key parameters:

```mermaid
graph TD
    subgraph "Critical Parameters"
        tau["Soft Update Rate (tau)"]
        lr["Learning Rate"]
        noise["Exploration Noise"]
        batch["Batch Size"]
    end
    
    subgraph "Impact"
        convergence["Convergence Speed"]
        stability["Training Stability"]
        exploration["Exploration-Exploitation Balance"]
    end
    
    tau -->|"Too high: unstable\nToo low: slow"| stability
    tau -->|"Moderate values"| convergence
    lr -->|"Directly affects"| convergence
    noise -->|"Controls"| exploration
    batch -->|"Affects gradient\nestimation quality"| stability
```

Parameter recommendations based on repository experiments:
- Tau (soft update coefficient): Avoid aggressive values (0.1, 0.5) which can disrupt training. Values around 0.005 are more stable but converge slower.
- Learning rate: Significant impact on training speed. Requires tuning for each environment.
- Policy noise and noise clipping (for TD3): Critical for accurate value function estimation.

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:18-26]()

## Monitoring Training Progress

The implementations in this repository use TensorboardX for logging and visualizing training progress.

```mermaid
flowchart TD
    subgraph "Logging Components"
        agent["Agent"] -->|"Sends metrics"| logger["TensorboardX Writer"]
        logger -->|"Writes to"| logs["Log Files"]
    end
    
    subgraph "Key Metrics"
        reward["Episode Rewards"]
        actor_loss["Actor Loss"]
        critic_loss["Critic Loss"]
        value_estimates["Value Estimates"]
    end
    
    agent -->|"Computes"| reward & actor_loss & critic_loss & value_estimates
    reward & actor_loss & critic_loss & value_estimates -->|"Recorded in"| logger
```

Example of setting up logging:
```python
from tensorboardX import SummaryWriter
writer = SummaryWriter("./logs")
# Pass writer to your agent
agent = PPO(env, writer)
```

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:95-107](), [ProximalPolicyOptimization(PPO)/PPOMedium/train.py:4-5]()

## Saving Trained Models

The repository provides methods to save trained models for later use or evaluation.

```mermaid
flowchart LR
    subgraph "Model Saving Process"
        A["Training Loop"] -->|"At intervals or\nend of training"| B["Save Model State"]
        B -->|"Actor weights"| C["Actor Model File"]
        B -->|"Critic weights"| D["Critic Model File"]
    end
```

Example code for saving models:
```python
# After training
agent.save_model("./saved_models")
```

For PPO implementations, the model saving includes timestamps to differentiate between different training runs.

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:185-197](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:384-388]()

## Common Training Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Slow convergence | Learning rate too low | Increase learning rate |
| Training instability | Too aggressive soft update (tau) | Reduce tau value (e.g., to 0.005) |
| Poor performance | Insufficient exploration | Adjust noise parameters |
| Low sample efficiency | Basic experience replay | Try implementing PER (with ~17% speed tradeoff) |
| Failure in sparse reward environments | Difficulty learning from rare successes | Implement HER |
| Divergent behavior | Overestimation bias in critic | For TD3, ensure twin critics are functioning properly |

Sources: [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:3-26]()

## Cross-Algorithm Training Considerations

Different algorithm families have distinct training considerations:

| Algorithm Family | Key Training Considerations |
|------------------|---------------------------|
| Value-based (DQN, etc.) | Replay buffer size, target network update frequency |
| Policy Gradient (REINFORCE, etc.) | Variance reduction techniques, learning rate |
| Actor-Critic (PPO, TD3, SAC) | Balance between actor and critic updates, exploration strategies |
| Multi-Agent (MADDPG) | Decentralized execution with centralized training |

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:61-107](), [TwinDelayedDeepDeterministicPolicyGradient(TD3)/readme.md:9-14]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py](ProximalPolicyOptimization(PPO)/PPOGitHub/environment.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py](ProximalPolicyOptimization(PPO)/PPOGitHub/model.py)
- [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py](ProximalPolicyOptimization(PPO)/PPOGitHub/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/model.py](ProximalPolicyOptimization(PPO)/PPOMedium/model.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/test.py](ProximalPolicyOptimization(PPO)/PPOMedium/test.py)
- [ProximalPolicyOptimization(PPO)/PPOMedium/train.py](ProximalPolicyOptimization(PPO)/PPOMedium/train.py)
- [SoftActorCritic(SAC)/SoftActorCritic/models.py](SoftActorCritic(SAC)/SoftActorCritic/models.py)
- [SoftActorCritic(SAC)/SoftActorCritic/predict.py](SoftActorCritic(SAC)/SoftActorCritic/predict.py)
- [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml](SoftActorCritic(SAC)/SoftActorCritic/settings.yaml)
- [SoftActorCritic(SAC)/SoftActorCritic/train.py](SoftActorCritic(SAC)/SoftActorCritic/train.py)

</details>



This page provides a comprehensive guide on how to test and evaluate reinforcement learning models implemented in the repository. It covers both evaluation during training and testing of pre-trained models. For information about training models, see [Training Models](#7.2).

## Introduction to Testing and Evaluation

Testing and evaluation are critical components of the reinforcement learning development lifecycle. In this repository, evaluation serves two primary purposes:

1. **During Training**: Periodically assessing model performance to track learning progress
2. **After Training**: Testing fully trained models to validate their capabilities in the target environment

The repository implements several evaluation approaches across different algorithms, with common patterns shared between implementations.

```mermaid
flowchart TD
    subgraph "Testing and Evaluation Workflow"
        T["Training"] --> PE["Periodic Evaluation"]
        T --> C["Checkpoint Saving"]
        C --> PT["Pre-trained Model"]
        PE --> M["Evaluation Metrics"]
        PT --> FM["Final Model Testing"]
        FM --> R["Results Analysis"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:431-453](), [SoftActorCritic(SAC)/SoftActorCritic/predict.py:4-39]()

## Evaluation During Training

Most algorithms in the repository implement periodic evaluation during training to track learning progress. This is typically done by:

1. Temporarily setting the policy network to evaluation mode
2. Running the current policy for a fixed number of episodes
3. Computing the average reward across these episodes
4. Logging the results to a monitoring system (e.g., TensorboardX)

### SAC Evaluation Implementation

In the Soft Actor-Critic implementation, the model is evaluated periodically during training using the `_eval` method. The evaluation frequency is controlled by the `eval_interval` parameter in the settings file.

```mermaid
flowchart LR
    subgraph "_eval method in SAC Agent"
        Start["Set actor to eval mode"] --> Run["Run eval_episodes episodes"]
        Run --> Collect["Collect rewards"]
        Collect --> Avg["Calculate average reward"]
        Avg --> End["Return to train mode"]
    end
```

The key components of the SAC evaluation process are:

| Component | Description | Configuration Parameter |
|-----------|-------------|-------------------------|
| Evaluation Frequency | How often to evaluate during training | `eval_interval` |
| Number of Episodes | How many episodes to run during each evaluation | `eval_episodes` |
| Action Selection | Uses mean of action distribution without exploration noise | N/A |
| Metrics | Average reward across evaluation episodes | N/A |

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:431-453](), [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml:42-43]()

### PPO Evaluation

Similar to SAC, the PPO implementation also includes an evaluation mechanism during training. In PPO, evaluation results are logged to the training history and can be visualized using TensorboardX.

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:104-106](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:395-412]()

## Testing Trained Models

After training is complete, you can load a saved model and test it in the environment. The repository provides dedicated testing scripts for each algorithm implementation.

### Model Loading Process

```mermaid
flowchart TD
    subgraph "Model Testing Process"
        LC["Load Configuration"] --> LM["Load Model"]
        LM --> CE["Create Environment"]
        CE --> RA["Run Agent in Environment"]
        RA --> CMS["Collect Metrics/Statistics"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/predict.py:4-39](), [ProximalPolicyOptimization(PPO)/PPOMedium/test.py:1-26](), [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py:1-16]()

### Testing SAC Models

The SAC implementation includes a dedicated `predict.py` script for testing trained models. Here's how to use it:

1. Ensure the model path is correctly specified in the `settings.yaml` file under `actor_model_dir`
2. Run the prediction script:

```
python SoftActorCritic(SAC)/SoftActorCritic/predict.py
```

The script will:
- Load the specified actor model
- Run it for 10 evaluation episodes
- Render the environment (visual display)
- Calculate and display the average reward

Sources: [SoftActorCritic(SAC)/SoftActorCritic/predict.py:4-39](), [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml:54-56]()

### Testing PPO Models

There are two PPO implementations in the repository, each with its own testing approach:

#### PPOMedium Implementation

```python
# Example usage of PPOMedium test script
python ProximalPolicyOptimization(PPO)/PPOMedium/test.py
```

This script:
- Loads a predefined model
- Creates the environment
- Renders the agent's performance visually
- Prints action and reward information for each step

Sources: [ProximalPolicyOptimization(PPO)/PPOMedium/test.py:1-26]()

#### PPOGitHub Implementation

```python
# Example usage of PPOGitHub test script
python ProximalPolicyOptimization(PPO)/PPOGitHub/test.py --config_file path/to/config.yaml
```

This implementation uses a `test` method within the `PPOClip` class that:
- Runs for 10 episodes
- Renders the environment
- Collects and displays rewards for each episode

Sources: [ProximalPolicyOptimization(PPO)/PPOGitHub/test.py:1-16](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:395-412]()

## Evaluation Architecture and Components

The evaluation system in the repository follows a common architecture across algorithms, with some algorithm-specific variations.

```mermaid
flowchart TD
    subgraph "Evaluation System Architecture"
        Config["Configuration Parameters"] --> Agent["Agent"]
        Agent --> |"State"|Actor["Actor Network"]
        Actor --> |"Action"|Env["Environment"]
        Env --> |"Next State, Reward, Done"|Agent
        Agent --> |"Collect Rewards"|Metrics["Evaluation Metrics"]
    end
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:431-453](), [ProximalPolicyOptimization(PPO)/PPOGitHub/model.py:395-412]()

### Key Components in SAC Evaluation

```mermaid
classDiagram
    class Agent {
        _eval()
        learn()
        save_model()
    }
    class Actor {
        forward()
        choose_action()
    }
    class Environment {
        reset()
        step()
    }
    Agent --> Actor : uses
    Agent --> Environment : interacts with
```

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:143-468]()

## Evaluation Settings Configuration

Evaluation parameters can be configured in the respective settings files for each algorithm. For SAC, the settings are in `settings.yaml`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `eval_interval` | Number of episodes between evaluations during training | 20 |
| `eval_episodes` | Number of episodes to run during each evaluation | 10 |
| `actor_model_dir` | Path to the saved actor model for testing | Path to .pth file |

Sources: [SoftActorCritic(SAC)/SoftActorCritic/settings.yaml:41-56]()

## Visualizing Evaluation Results

During training, evaluation results are logged to TensorboardX, allowing you to visualize learning progress. This is particularly useful for:

1. Tracking average reward over time
2. Identifying plateaus or drops in performance
3. Comparing different hyperparameter configurations

You can view these logs using TensorboardX with:

```
tensorboard --logdir=path/to/log_dir
```

Where `log_dir` corresponds to the directory specified in the algorithm's configuration.

Sources: [SoftActorCritic(SAC)/SoftActorCritic/models.py:282](), [ProximalPolicyOptimization(PPO)/PPOMedium/model.py:105-106]()

## Best Practices for Testing and Evaluation

1. **Multiple Evaluation Episodes**: Always evaluate across multiple episodes to account for environment stochasticity
2. **Separate Test Environments**: For fair comparison, use the same random seeds or separate test environments
3. **Deterministic Policy for Testing**: Consider using the mean action (removing exploration noise) during testing
4. **Visualization**: Enable rendering to visually inspect agent behavior
5. **Multiple Metrics**: Look beyond just reward - consider success rate, episode length, etc.

## Conclusion

The testing and evaluation systems in this repository provide robust tools for assessing reinforcement learning model performance. By leveraging these tools, you can track learning progress during training and thoroughly test trained models to ensure they perform as expected in their target environments.