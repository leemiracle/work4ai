<!-- source: DeepWiki mcp.deepwiki.com · repo Phoenix-Shen/ReinforcementLearning · page 3 Policy-Based Methods · fetched 2026-12-07 -->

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

