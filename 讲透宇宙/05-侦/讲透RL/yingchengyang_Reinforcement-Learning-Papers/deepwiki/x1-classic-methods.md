<!-- source: DeepWiki mcp.deepwiki.com · repo yingchengyang/Reinforcement-Learning-Papers · extra page Classic Methods · fetched 2026-12-07 -->

# Classic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers foundational model-free reinforcement learning algorithms that form the backbone of modern RL research. These classic methods established key paradigms including value-based learning, policy optimization, actor-critic architectures, and maximum entropy frameworks. The algorithms documented here represent the essential building blocks that later methods extend and improve upon.

For exploration techniques that build upon these foundations, see [3.1.2](#3.1.2). For representation learning approaches, see [3.1.3](#3.1.3). For current state-of-the-art methods, see [3.1.4](#3.1.4).

## Algorithm Taxonomy and Evolution

The classic model-free RL methods can be organized into several key paradigms based on their underlying approach to policy learning:

### Value-Based Methods Evolution

```mermaid
graph TD
    A["DQN<br/>Nature15"] --> B["Double DQN<br/>AAAI16"]
    A --> C["Dueling DQN<br/>ICML16"]
    A --> D["Priority Sampling<br/>ICLR16"]
    B --> E["Rainbow<br/>AAAI18"]
    C --> E
    D --> E
    
    A1["Q-Learning<br/>tabular"] --> A
    
    A --> F["Overestimation Problem"]
    B --> G["Action Selection Decoupling"]
    C --> H["Value Function Decomposition"]
    D --> I["Experience Prioritization"]
```

Sources: [README.md:54-58]()

### Policy Gradient Methods Evolution

```mermaid
graph TD
    A["Policy Gradient<br/>NeurIPS99"] --> B["Actor-Critic<br/>A2C"]
    B --> C["A3C<br/>ICML16"]
    A --> D["TRPO<br/>ICML15"]
    D --> E["PPO<br/>arxiv17"]
    
    A --> F["REINFORCE<br/>baseline"]
    F --> B
    B --> G["Variance Reduction"]
    C --> H["Asynchronous Training"]
    D --> I["Trust Region Constraint"]
    E --> J["Clipped Surrogate Objective"]
```

Sources: [README.md:59-63]()

### Deterministic Policy Methods

```mermaid
graph TD
    A["DPG<br/>ICML14"] --> B["DDPG<br/>ICLR16"]
    B --> C["TD3<br/>ICML18"]
    
    A --> D["Deterministic Policy Gradient Theorem"]
    B --> E["DQN Ideas + DPG"]
    C --> F["Double Q-Learning for Continuous Control"]
    
    B --> G["Replay Buffer"]
    B --> H["Target Networks"]
    C --> I["Twin Critics"]
    C --> J["Delayed Policy Updates"]
```

Sources: [README.md:64-66]()

## Technical Characteristics Matrix

The classic methods exhibit different characteristics across key dimensions:

### Policy Types and Action Spaces

```mermaid
graph LR
    subgraph "Value-Based"
        A["DQN"] --> A1["Discrete Actions"]
        B["Double DQN"] --> A1
        C["Dueling DQN"] --> A1
        D["Rainbow"] --> A1
    end
    
    subgraph "Policy Gradient"
        E["PG"] --> E1["Continuous/Discrete"]
        F["TRPO"] --> E1
        G["PPO"] --> E1
        H["A2C/A3C"] --> E1
    end
    
    subgraph "Deterministic PG"
        I["DPG"] --> I1["Continuous"]
        J["DDPG"] --> I1
        K["TD3"] --> I1
    end
    
    subgraph "Max Entropy"
        L["SQL"] --> L1["Mainly Continuous"]
        M["SAC"] --> L1
    end
```

Sources: [README.md:52-68]()

### On-Policy vs Off-Policy Learning

```mermaid
graph TB
    subgraph "Off-Policy Methods"
        A["DQN Family"]
        B["DDPG"]
        C["TD3"] 
        D["SAC"]
        E["SQL"]
        
        A --> A1["Experience Replay"]
        B --> A1
        C --> A1
        D --> A1
        E --> A1
    end
    
    subgraph "On-Policy Methods"
        F["TRPO"]
        G["PPO"]
        
        F --> F1["Current Policy Samples"]
        G --> F1
    end
    
    subgraph "Both"
        H["PG"]
        I["A2C/A3C"]
        
        H --> H1["Depends on Implementation"]
        I --> H1
    end
```

Sources: [README.md:52-68]()

## Core Algorithm Categories

### Value Function Approximation Methods

The DQN family represents the foundation of deep value-based RL, extending Q-learning to high-dimensional state spaces through neural network function approximation.

**DQN (Deep Q-Network)**: Introduced replay buffers and target networks to stabilize training. Uses epsilon-greedy exploration and minimizes temporal difference error.

**Double DQN**: Addresses overestimation bias by decoupling action selection and evaluation using separate networks.

**Dueling DQN**: Decomposes Q-function into state value and advantage streams: `Q(s,a) = V(s) + A(s,a) - mean(A(s,·))`.

**Rainbow**: Combines six DQN improvements including distributional RL, noisy networks, and multi-step learning.

Sources: [README.md:54-58]()

### Policy Optimization Methods

**Policy Gradient (PG)**: Directly optimizes policy parameters using the policy gradient theorem: `∇θ J(θ) = E[∇θ log π(a|s) Q(s,a)]`.

**TRPO (Trust Region Policy Optimization)**: Constrains policy updates within a trust region to ensure monotonic improvement using KL divergence constraints.

**PPO (Proximal Policy Optimization)**: Simplifies TRPO by replacing hard constraints with a clipped surrogate objective: `min(r(θ)A, clip(r(θ), 1-ε, 1+ε)A)`.

Sources: [README.md:59-63]()

### Actor-Critic Architectures

**Actor-Critic (A2C)**: Combines policy gradients (actor) with value function estimation (critic) to reduce variance.

**A3C (Asynchronous Advantage Actor-Critic)**: Extends A2C with asynchronous parallel training and shared network parameters.

The actor-critic framework enables both policy improvement and value estimation within a unified architecture.

Sources: [README.md:60-61]()

### Maximum Entropy Reinforcement Learning

**Soft Q-Learning (SQL)**: Introduces entropy regularization to encourage exploration: `π*(a|s) ∝ exp(Q*(s,a)/α)`.

**SAC (Soft Actor-Critic)**: Combines off-policy learning with maximum entropy objectives, using reparameterized policies and twin critic networks.

These methods balance reward maximization with policy entropy to improve exploration and robustness.

Sources: [README.md:67-68]()

## Implementation Patterns and Design Choices

### Network Architectures

```mermaid
graph TD
    subgraph "Value-Based Networks"
        A["State Input"] --> B["Feature Extraction"]
        B --> C["Q-Values Output"]
        
        D["Dueling Architecture"]
        D --> E["Value Stream"]
        D --> F["Advantage Stream"]
        E --> G["Q-Value Combination"]
        F --> G
    end
    
    subgraph "Actor-Critic Networks"
        H["Shared Features"] --> I["Policy Head"]
        H --> J["Value Head"]
        
        K["Separate Networks"]
        K --> L["Actor Network"]
        K --> M["Critic Network"]
    end
    
    subgraph "Continuous Control"
        N["State Input"] --> O["Actor Network"]
        O --> P["Action Output"]
        
        N --> Q["Critic Network"]
        P --> Q
        Q --> R["Q-Value Output"]
    end
```

Sources: [README.md:54-68]()

### Training Stabilization Techniques

Key stabilization methods introduced by classic algorithms:

1. **Experience Replay**: Store and sample past experiences to break temporal correlations
2. **Target Networks**: Use slowly updated target networks for stable learning targets  
3. **Gradient Clipping**: Prevent exploding gradients in policy optimization
4. **Trust Region Constraints**: Limit policy update magnitudes to ensure stability
5. **Double Q-Learning**: Reduce overestimation bias through action decoupling

These techniques became standard components in subsequent RL algorithms.

Sources: [README.md:54-68]()

## Key Theoretical Contributions

### Policy Gradient Theorem
Establishes the foundation for direct policy optimization by providing an unbiased gradient estimator for expected returns.

### Deterministic Policy Gradient Theorem  
Extends policy gradients to deterministic policies, enabling efficient continuous control with function approximation.

### Maximum Entropy Framework
Formalizes the trade-off between reward maximization and exploration through entropy regularization.

### Trust Region Methods
Provide theoretical guarantees for monotonic policy improvement through constrained optimization.

Sources: [README.md:59-68]()

## Practical Impact and Legacy

These classic methods established fundamental patterns that persist in modern RL:

- **Value function approximation** from DQN enables deep RL in complex environments
- **Policy optimization** from TRPO/PPO provides stable learning for continuous control
- **Actor-critic architectures** combine benefits of value-based and policy-based methods  
- **Off-policy learning** from DDPG/SAC enables sample-efficient continuous control
- **Maximum entropy principles** improve exploration and robustness

The algorithmic innovations and design patterns from these classic methods form the foundation for virtually all subsequent model-free RL research.

Sources: [README.md:49-68]()

---

