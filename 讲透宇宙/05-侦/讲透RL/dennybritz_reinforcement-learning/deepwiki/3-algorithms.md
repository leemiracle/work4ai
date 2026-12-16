<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/README.md](DP/README.md)
- [DQN/README.md](DQN/README.md)
- [FA/README.md](FA/README.md)
- [MC/README.md](MC/README.md)
- [PolicyGradient/README.md](PolicyGradient/README.md)
- [README.md](README.md)
- [TD/README.md](TD/README.md)

</details>



This page provides an overview of the reinforcement learning (RL) algorithms implemented in the repository, from basic model-based approaches to advanced deep learning methods. It describes the progression and relationships between different algorithm families and serves as a high-level guide to the repository's algorithm implementations.

For detailed explanations of core reinforcement learning concepts including Markov Decision Processes, see [Core Reinforcement Learning Concepts](#2).

## Algorithm Progression

The repository implements a progressive series of reinforcement learning algorithms, each building upon concepts from previous approaches:

```mermaid
graph TD
    MDP["Markov Decision Processes"] --> DP["Dynamic Programming"]
    MDP --> ModelFree["Model-Free Methods"]
    
    DP --> PE["Policy Evaluation"]
    DP --> PI["Policy Iteration"] 
    DP --> VI["Value Iteration"]
    
    ModelFree --> MC["Monte Carlo Methods"]
    ModelFree --> TD["Temporal Difference"]
    
    MC --> MCPred["MC Prediction"]
    MC --> MCControl["MC Control (ε-greedy)"]
    MC --> MCOffPolicy["MC Off-Policy Control"]
    
    TD --> SARSA["SARSA (On-Policy)"]
    TD --> QL["Q-Learning (Off-Policy)"]
    
    QL --> FA["Function Approximation"]
    FA --> LinearFA["Linear Function Approximation"]
    LinearFA --> DQN["Deep Q-Network (DQN)"]
    
    DQN --> DDQN["Double DQN"]
    
    ModelFree --> PG["Policy Gradient Methods"]
    PG --> REINFORCE["REINFORCE with Baseline"]
    PG --> AC["Actor-Critic"]
    AC --> A3C["Asynchronous Advantage Actor-Critic"]
```

Sources: [README.md:13-25]()

## Algorithm Taxonomy

The following diagram categorizes the implemented algorithms by their key characteristics:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"] --> ModelBased["Model-Based"]
    RL --> ModelFree["Model-Free"]
    
    ModelBased --> DP["Dynamic Programming"]
    
    ModelFree --> ValueBased["Value-Based"]
    ModelFree --> PolicyBased["Policy-Based"]
    
    ValueBased --> MCValue["Monte Carlo Methods"]
    ValueBased --> TDValue["Temporal Difference"]
    ValueBased --> FAValue["Function Approximation"]
    
    TDValue --> OnPolicy["On-Policy: SARSA"]
    TDValue --> OffPolicy["Off-Policy: Q-Learning"]
    
    FAValue --> LinearFA["Linear: Q with FA"]
    FAValue --> DeepFA["Deep: DQN, Double DQN"]
    
    PolicyBased --> DirectPG["Direct: REINFORCE"]
    PolicyBased --> ActorCritic["Actor-Critic Methods"]
    
    ActorCritic --> DiscreteAC["Discrete Action Spaces"]
    ActorCritic --> ContinuousAC["Continuous Action Spaces"]
    ActorCritic --> A3C["Asynchronous Methods (A3C)"]
```

Sources: [README.md:26-47](), [TD/README.md:1-25](), [PolicyGradient/README.md:15-28]()

## Implemented Algorithms

The repository contains implementations of the following key algorithms:

| Category | Algorithm | Implementation | Environment |
|----------|-----------|----------------|------------|
| **Dynamic Programming** | Policy Evaluation | [DP/Policy Evaluation Solution.ipynb]() | GridWorld |
| | Policy Iteration | [DP/Policy Iteration Solution.ipynb]() | GridWorld |
| | Value Iteration | [DP/Value Iteration Solution.ipynb]() | GridWorld |
| **Monte Carlo** | MC Prediction | [MC/MC Prediction Solution.ipynb]() | Blackjack |
| | MC Control (ε-greedy) | [MC/MC Control with Epsilon-Greedy Policies Solution.ipynb]() | Blackjack |
| | Off-Policy MC Control | [MC/Off-Policy MC Control with Weighted Importance Sampling Solution.ipynb]() | Blackjack |
| **Temporal Difference** | SARSA | [TD/SARSA Solution.ipynb]() | Windy GridWorld |
| | Q-Learning | [TD/Q-Learning Solution.ipynb]() | Cliff Walking |
| **Function Approximation** | Q-Learning with Linear FA | [FA/Q-Learning with Value Function Approximation Solution.ipynb]() | Mountain Car |
| **Deep Q-Learning** | DQN | [DQN/Deep Q Learning Solution.ipynb]() | Atari Games |
| | Double DQN | [DQN/Double DQN Solution.ipynb]() | Atari Games |
| **Policy Gradient** | REINFORCE with Baseline | [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb]() | Cliff Walking |
| | Actor-Critic with Baseline | [PolicyGradient/CliffWalk Actor Critic Solution.ipynb]() | Cliff Walking |
| | Actor-Critic for Continuous Actions | [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb]() | Mountain Car |
| | Asynchronous Advantage Actor-Critic (A3C) | [PolicyGradient/a3c/]() | Atari Games |

Sources: [README.md:27-46]()

## Algorithm-Environment Relationships

Different algorithms are designed to work with specific environments based on their complexity and characteristics:

```mermaid
graph LR
    subgraph "Environments"
        Grid["GridWorld"]
        BJ["Blackjack"]
        Windy["Windy GridWorld"]
        Cliff["Cliff Walking"]
        Mountain["Mountain Car"]
        Atari["Atari Games"]
    end
    
    subgraph "Algorithms"
        DP["Dynamic Programming"]
        MC["Monte Carlo Methods"]
        SARSA["SARSA"]
        QL["Q-Learning"]
        FA["Function Approximation"]
        DQN["Deep Q-Network"]
        DDQN["Double DQN"]
        REINFORCE["REINFORCE"]
        AC["Actor-Critic"]
        A3C["A3C"]
    end
    
    Grid --> DP
    BJ --> MC
    Windy --> SARSA
    Cliff --> QL
    Cliff --> REINFORCE
    Cliff --> AC
    Mountain --> FA
    Mountain --> AC
    Atari --> DQN
    Atari --> DDQN
    Atari --> A3C
```

Sources: [DP/README.md:34-50](), [MC/README.md:39-49](), [TD/README.md:43-50](), [FA/README.md:37-42](), [DQN/README.md:42-49](), [PolicyGradient/README.md:50-64]()

## Model-Based Methods: Dynamic Programming

Dynamic Programming (DP) methods assume perfect knowledge of the environment's Markov Decision Process (MDP) model. They use full backups based on the Bellman equations to iteratively improve value functions and policies.

### Key Characteristics

- Requires complete model of the environment (transition probabilities and rewards)
- Bootstraps from future state estimates
- Computationally intensive for large state spaces
- Provides foundation for more advanced methods

### DP Algorithms

1. **Policy Evaluation**: Calculates the state-value function V(s) for a given policy
2. **Policy Improvement**: Updates policy to act greedily with respect to current value function
3. **Policy Iteration**: Alternates between policy evaluation and policy improvement
4. **Value Iteration**: Combines policy evaluation and improvement in a single update step

Sources: [DP/README.md:1-21]()

## Model-Free Prediction & Control: Monte Carlo Methods

Monte Carlo (MC) methods learn directly from complete episodes of experience without requiring a model of the environment's dynamics. They estimate value functions by averaging returns from complete episodes.

### Key Characteristics

- No model required (model-free)
- Works with episodic tasks (requires episodes to terminate)
- Updates only at the end of episodes
- High variance but unbiased estimates
- Simple conceptually and easy to implement

### MC Algorithms

1. **MC Prediction**: Estimates state-value function by averaging returns
2. **MC Control with ε-greedy policies**: On-policy control method
3. **MC Off-Policy Control with Importance Sampling**: Learns optimal policy while following exploratory policy

Sources: [MC/README.md:1-22]()

## Model-Free Prediction & Control: Temporal Difference Learning

Temporal Difference (TD) learning combines ideas from Monte Carlo and Dynamic Programming. Like MC, TD learns directly from experience without a model. Like DP, TD bootstraps from future state value estimates.

### Key Characteristics

- No model required (model-free)
- Can learn from incomplete episodes (online learning)
- Updates at each step (not just at episode end)
- Lower variance than MC but introduces bias
- More efficient than MC in non-stationary environments

### TD Algorithms

1. **SARSA (On-Policy TD Control)**: Updates using the action actually taken under current policy
2. **Q-Learning (Off-Policy TD Control)**: Updates using the maximum value regardless of action taken

Sources: [TD/README.md:1-24]()

## Function Approximation

Function approximation methods extend RL to large or continuous state spaces by replacing the tabular value function with a parameterized function approximator.

### Key Characteristics

- Generalizes across similar states
- Handles large or continuous state spaces
- Uses supervised learning techniques to update value function
- Can use various function approximators (linear, neural networks, etc.)
- May suffer from instability and divergence issues

### Function Approximation Algorithms

1. **Q-Learning with Linear Function Approximation**: Uses feature vectors and linear combination for function approximation

Sources: [FA/README.md:1-20]()

## Deep Q-Networks (DQN)

Deep Q-Networks combine Q-learning with deep neural networks as function approximators, allowing RL to handle high-dimensional observation spaces.

### Key Characteristics

- Uses deep neural networks as function approximators
- Employs experience replay to break correlations between samples
- Uses target networks to reduce instability during training
- Can learn directly from raw pixels
- Capable of human-level performance on Atari games

### DQN Algorithms

1. **Deep Q-Network (DQN)**: Uses experience replay and target network to stabilize learning
2. **Double DQN**: Addresses overestimation bias in Q-learning by decoupling action selection and evaluation

Sources: [DQN/README.md:1-18]()

## Policy Gradient Methods

Policy Gradient methods directly parameterize and optimize the policy without relying on a value function. They're particularly useful for continuous action spaces and stochastic policies.

### Key Characteristics

- Directly optimizes policy parameters
- Works well in continuous action spaces
- Naturally handles stochastic policies
- Can leverage state-dependent baselines to reduce variance
- Compatible with function approximation

### Policy Gradient Algorithms

1. **REINFORCE with Baseline**: Monte Carlo policy gradient with a baseline to reduce variance
2. **Actor-Critic**: Combines policy gradient (actor) with value function estimation (critic)
3. **Actor-Critic for Continuous Action Spaces**: Extends actor-critic to continuous actions
4. **Asynchronous Advantage Actor-Critic (A3C)**: Parallel actor-critic implementation using multiple agents

Sources: [PolicyGradient/README.md:1-28]()

## Code Structure and Implementation

The repository organizes algorithms into directories by family, with each algorithm implemented as a Jupyter notebook:

```mermaid
graph TD
    Repo["Repository Root"] --> DP["DP/"]
    Repo --> MC["MC/"]
    Repo --> TD["TD/"]
    Repo --> FA["FA/"]
    Repo --> DQN["DQN/"]
    Repo --> PG["PolicyGradient/"]
    
    DP --> DPFiles["Policy Evaluation.ipynb
                    Policy Iteration.ipynb
                    Value Iteration.ipynb"]
    
    MC --> MCFiles["MC Prediction.ipynb
                    MC Control with Epsilon-Greedy Policies.ipynb
                    Off-Policy MC Control with Weighted Importance Sampling.ipynb"]
    
    TD --> TDFiles["SARSA.ipynb
                    Q-Learning.ipynb"]
    
    FA --> FAFiles["Q-Learning with Value Function Approximation.ipynb"]
    
    DQN --> DQNFiles["Deep Q Learning.ipynb
                      Double DQN.ipynb"]
    
    PG --> PGFiles["CliffWalk REINFORCE with Baseline.ipynb
                    CliffWalk Actor Critic.ipynb
                    Continuous MountainCar Actor Critic.ipynb
                    a3c/"]
```

Sources: [README.md:13-25](), [README.md:27-46]()

## Key Algorithm Components

The following diagram shows the essential components of each algorithm family and how they are implemented:

```mermaid
graph TD
    DP["Dynamic Programming"] --> DPComp["Components:
    - State value function (V)
    - Policy function (π)
    - Bellman update operations
    - Policy improvement step"]
    
    MC["Monte Carlo Methods"] --> MCComp["Components:
    - Episode generation
    - Return calculation
    - Value function updates
    - Epsilon-greedy exploration
    - Importance sampling (off-policy)"]
    
    TD["Temporal Difference"] --> TDComp["Components:
    - TD target calculation
    - TD error computation
    - Action-value function (Q)
    - Epsilon-greedy policy
    - SARSA vs Q-Learning updates"]
    
    FA["Function Approximation"] --> FAComp["Components:
    - Feature representation
    - Linear approximator
    - Gradient descent updates
    - Experience management"]
    
    DQN["Deep Q-Network"] --> DQNComp["Components:
    - Convolutional neural network
    - Experience replay buffer
    - Target network
    - Epsilon-greedy policy
    - Double Q-learning (for DDQN)"]
    
    PG["Policy Gradient"] --> PGComp["Components:
    - Policy network
    - Value network (for Actor-Critic)
    - Advantage calculation
    - Policy gradient updates
    - Parallel agents (for A3C)"]
```

Sources: [DP/README.md:11-21](), [MC/README.md:14-22](), [TD/README.md:14-25](), [FA/README.md:11-20](), [DQN/README.md:11-18](), [PolicyGradient/README.md:15-28]()

## Algorithm Performance Characteristics

Different algorithms have different strengths and weaknesses regarding various performance metrics:

| Algorithm | Sample Efficiency | Computational Efficiency | Function Approximation | Continuous Actions | Stability |
|-----------|-------------------|--------------------------|------------------------|-------------------|-----------|
| **Dynamic Programming** | N/A (requires model) | Low (full sweeps) | No | No | Stable |
| **Monte Carlo** | Low | Medium | Compatible | Compatible | Stable |
| **SARSA/Q-Learning** | Medium | High | Compatible | No | Stable (tabular) |
| **DQN/Double DQN** | Medium | Low | Yes (deep networks) | No | Requires stabilization |
| **REINFORCE** | Low | Medium | Compatible | Yes | Stable but high variance |
| **Actor-Critic** | Medium | Medium | Compatible | Yes | Moderate stability |
| **A3C** | High | High (parallel) | Yes (deep networks) | Yes | More stable than basic methods |

Sources: [DP/README.md:11-21](), [MC/README.md:14-22](), [TD/README.md:14-25](), [FA/README.md:11-20](), [DQN/README.md:11-18](), [PolicyGradient/README.md:15-28]()

## Conclusion

This repository implements a comprehensive progression of reinforcement learning algorithms, from foundational approaches like Dynamic Programming to advanced methods like Asynchronous Advantage Actor-Critic (A3C). Each algorithm builds upon concepts from previous approaches, providing a structured learning path through the field of reinforcement learning.

For specific details on each algorithm family, please see the following pages:
- [Dynamic Programming](#3.1)
- [Monte Carlo Methods](#3.2)
- [Temporal Difference Learning](#3.3)
- [Function Approximation](#3.4)
- [Deep Q-Networks](#3.5)
- [Policy Gradient Methods](#3.6)

Sources: [README.md:1-10](), [README.md:26-47]()

---

