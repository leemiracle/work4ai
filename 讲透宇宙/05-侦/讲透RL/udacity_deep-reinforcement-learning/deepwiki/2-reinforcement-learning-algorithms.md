<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · page 2 Reinforcement Learning Algorithms · fetched 2026-11-13 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finance/text_images/RL.png](finance/text_images/RL.png)

</details>



This document provides a technical overview of the reinforcement learning algorithms implemented in the Udacity Deep Reinforcement Learning repository. It covers both traditional reinforcement learning methods and advanced deep reinforcement learning approaches, explaining their implementation characteristics and relationships to each other.

For detailed information about specific algorithms, see [DDPG (Deep Deterministic Policy Gradients)](#2.1) and [Actor-Critic Models](#2.2).

## Reinforcement Learning Framework

Reinforcement Learning (RL) is a computational approach where an agent learns to make decisions by interacting with an environment. The core components form a feedback loop:

### RL Interaction Loop

```mermaid
graph LR
    subgraph "Reinforcement Learning Framework"
        Agent["Agent"] --> |"Action a"| Environment["Environment"]
        Environment --> |"State s'"| Agent
        Environment --> |"Reward r"| Agent
        Agent --> |"Policy/Value Update"| Agent
    end
```

Sources: README.md

The key components in the codebase:
- **Agent**: Decision-making entity that learns from experience
- **Environment**: World model that provides states and rewards
- **State**: Representation of the current situation
- **Action**: What the agent can do in a given state
- **Reward**: Feedback signal indicating performance
- **Policy**: Strategy mapping states to actions
- **Value Function**: Estimate of expected future reward

## Algorithm Taxonomy and Implementation

The repository implements a comprehensive set of reinforcement learning algorithms, organized from fundamental methods to advanced deep RL approaches:

### Algorithm Classification

```mermaid
graph TD
    subgraph "Repository Algorithm Taxonomy"
        RL["Reinforcement Learning"] --> Basic["Basic RL"]
        RL --> Deep["Deep RL"]
        
        Basic --> DP["Dynamic Programming"]
        Basic --> MC["Monte Carlo Methods"]
        Basic --> TD["Temporal-Difference"]
        Basic --> FA["Function Approximation"]
        
        FA --> DISC["Discretization"]
        FA --> TC["Tile Coding"]
        
        Deep --> VB["Value-Based"]
        Deep --> PB["Policy-Based"]
        Deep --> AC["Actor-Critic"]
        
        VB --> DQN["Deep Q-Network (DQN)"]
        
        PB --> HC["Hill Climbing"]
        PB --> CEM["Cross-Entropy Method"]
        PB --> REINFORCE["REINFORCE"]
        
        AC --> PPO["Proximal Policy Optimization"]
        AC --> DDPG["Deep Deterministic Policy Gradients"]
    end
```

Sources: README.md

### Repository Code Structure to Algorithm Mapping

```mermaid
graph LR
    subgraph "Code-Concept Mapping"
        DP["Dynamic Programming"] --> DPImpl["dynamic-programming/"]
        MC["Monte Carlo"] --> MCImpl["monte-carlo/"]
        TD["Temporal-Difference"] --> TDImpl["temporal-difference/"]
        DISC["Discretization"] --> DISCImpl["discretization/"]
        TC["Tile Coding"] --> TCImpl["tile-coding/"]
        DQN["Deep Q-Network"] --> DQNImpl["dqn/"]
        HC["Hill Climbing"] --> HCImpl["hill-climbing/"]
        CEM["Cross-Entropy Method"] --> CEMImpl["cross-entropy/"]
        REINFORCE["REINFORCE"] --> REINFORCEImpl["reinforce/"]
        DDPG["DDPG"] --> DDPGPendulum["ddpg-pendulum/"]
        DDPG --> DDPGBipedal["ddpg-bipedal/"]
    end
```

Sources: README.md

## Basic Reinforcement Learning Algorithms

The repository implements several foundational RL algorithms that form the basis for more advanced approaches.

### Dynamic Programming

Located in the `dynamic-programming/` directory, these algorithms solve Markov Decision Processes (MDPs) when a perfect model of the environment is available.

**Implementations:**
- Policy Evaluation: Computes state-value function for a given policy
- Policy Improvement: Creates better policy from value function
- Policy Iteration: Alternates between evaluation and improvement
- Value Iteration: Combines steps for computational efficiency

**Requirements:** Complete knowledge of environment dynamics (transition probabilities and rewards)

**Application:** Used for solving the FrozenLake environment

Sources: README.md

### Monte Carlo Methods

Located in the `monte-carlo/` directory, these methods learn from complete episodes of experience without requiring prior knowledge of environment dynamics.

**Implementations:**
- First-visit MC: Updates based on first visit to a state
- Every-visit MC: Updates based on every visit
- MC Control: Combines evaluation and improvement

**Key characteristic:** Updates based on complete episode returns, no bootstrapping

**Application:** Used for solving the Blackjack environment

Sources: README.md

### Temporal-Difference Learning

Located in the `temporal-difference/` directory, TD methods combine ideas from Dynamic Programming and Monte Carlo by learning from experience while bootstrapping.

**Implementations:**
- SARSA: On-policy TD control algorithm
- Q-Learning: Off-policy TD control algorithm
- Expected SARSA: Uses expected future value instead of maximum

**Key characteristic:** Updates estimates based on other estimates (bootstrapping)

**Application:** Used for solving the CliffWalking environment

Sources: README.md

### Function Approximation

The repository implements two methods for handling continuous state spaces:

#### Discretization

Located in the `discretization/` directory, this method converts continuous state spaces into discrete bins.

**Implementation:** Uniform-Grid Discretization with Q-Learning

**Application:** Used for solving the MountainCar environment

Sources: README.md

#### Tile Coding

Located in the `tile-coding/` directory, this linear function approximation method uses multiple overlapping tilings of the state space.

**Key advantages:** Good generalization, computationally efficient

**Application:** Used for solving the Acrobot environment

Sources: README.md

## Deep Reinforcement Learning Algorithms

The repository implements several deep RL algorithms that use neural networks to represent value functions or policies.

### Value-Based Methods

#### Deep Q-Network (DQN)

Located in the `dqn/` directory, DQN extends Q-learning by using neural networks to approximate the action-value function.

**Key innovations:**
- Experience replay buffer to break correlations
- Target network to reduce instability
- Variants include Double DQN, Dueling DQN, and Priority Experience Replay

**Application:** Used for solving the LunarLander environment and the Navigation project

Sources: README.md

### Policy-Based Methods

These methods directly optimize the policy without necessarily using a value function.

#### Hill Climbing

Located in the `hill-climbing/` directory, this is a simple optimization technique that perturbs policy parameters and keeps changes that improve performance.

**Implementation:** Adaptive noise scaling

**Application:** Used for solving the CartPole environment

Sources: README.md

#### Cross-Entropy Method (CEM)

Located in the `cross-entropy/` directory, CEM is a black-box optimization method that iteratively refits a distribution over policy parameters.

**Implementation:** Maintains a distribution over policy parameters and refits to top performers

**Application:** Used for solving the MountainCarContinuous environment

Sources: README.md

#### REINFORCE

Located in the `reinforce/` directory, REINFORCE is a Monte Carlo policy gradient method that updates policy parameters based on episode returns.

**Implementation:** With and without baseline for variance reduction

**Application:** Used for solving the CartPole environment

Sources: README.md

### Actor-Critic Methods

These methods combine value-based and policy-based approaches using two network components:
- Actor: Policy network that determines actions
- Critic: Value network that evaluates actions

For detailed information, see [Actor-Critic Models](#2.2).

#### Proximal Policy Optimization (PPO)

PPO improves stability by constraining policy updates to stay close to the previous policy.

**Key feature:** Clipped surrogate objective function

**Application:** Used for continuous control tasks

Sources: README.md

#### Deep Deterministic Policy Gradients (DDPG)

Located in the `ddpg-pendulum/` and `ddpg-bipedal/` directories, DDPG combines DQN and deterministic policy gradients for continuous action spaces.

**Key components:**
- Actor-critic architecture
- Target networks
- Replay buffer
- Noise process for exploration

**Applications:** 
- Used for solving the Pendulum environment
- Used for solving the BipedalWalker environment
- Used for the Continuous Control project (Reacher environment)

For detailed information, see [DDPG (Deep Deterministic Policy Gradients)](#2.1).

Sources: README.md

## Algorithm Selection Guide

The repository demonstrates different algorithms for various types of problems. Below is a guide for when to use each algorithm:

### Algorithm Characteristics Comparison

| Algorithm | Action Space | State Space | Sample Efficiency | Stability | Off-policy Learning |
|-----------|--------------|-------------|-------------------|-----------|---------------------|
| Dynamic Programming | Discrete | Discrete | High (model-based) | High | N/A |
| Monte Carlo | Discrete | Discrete | Low | Medium | No |
| Q-Learning | Discrete | Discrete | Medium | Medium | Yes |
| SARSA | Discrete | Discrete | Medium | High | No |
| Discretization | Discrete | Continuous | Medium | Medium | Yes |
| Tile Coding | Discrete | Continuous | Medium | Medium | Yes |
| DQN | Discrete | Continuous | Medium | Medium | Yes |
| Hill Climbing | Both | Both | Low | Low | No |
| Cross-Entropy | Both | Both | Low | Low | No |
| REINFORCE | Both | Both | Low | Low | No |
| PPO | Both | Both | Medium | High | No |
| DDPG | Continuous | Continuous | Medium | Medium | Yes |

Sources: README.md

### Algorithm Selection Flowchart

```mermaid
graph TD
    Start["Algorithm Selection"] --> Q1{"Continuous Action Space?"}
    Q1 -->|"Yes"| Q2{"Sample Efficiency Important?"}
    Q1 -->|"No"| Q3{"Environment Model Available?"}
    
    Q2 -->|"Yes"| DDPG["DDPG (ddpg-pendulum/, ddpg-bipedal/)"]
    Q2 -->|"No"| PPO["PPO"]
    
    Q3 -->|"Yes"| DP["Dynamic Programming (dynamic-programming/)"]
    Q3 -->|"No"| Q4{"Continuous State Space?"}
    
    Q4 -->|"Yes"| Q5{"Off-policy Learning?"}
    Q4 -->|"No"| Q6{"Complete Episodes?"}
    
    Q5 -->|"Yes"| DQN["DQN (dqn/)"]
    Q5 -->|"No"| Q7{"Function Approximation?"}
    
    Q7 -->|"Yes"| TC["Tile Coding (tile-coding/)"]
    Q7 -->|"No"| DISC["Discretization (discretization/)"]
    
    Q6 -->|"Yes"| MC["Monte Carlo (monte-carlo/)"]
    Q6 -->|"No"| TD["TD Learning (temporal-difference/)"]
```

Sources: README.md

## Implementation Approaches

The repository demonstrates three main implementation approaches for reinforcement learning:

### 1. Tabular Methods

Used for environments with discrete state and action spaces. Values are stored in tables or arrays.

**Algorithms:** Dynamic Programming, Monte Carlo, Temporal-Difference

### 2. Linear Function Approximation

Used for environments with continuous state spaces but manageable complexity.

**Algorithms:** Discretization, Tile Coding

### 3. Neural Network Function Approximation

Used for complex environments with high-dimensional state spaces.

**Algorithms:** DQN, REINFORCE, PPO, DDPG

## Environment Compatibility

The repository demonstrates algorithms on various environments:

### Environment to Algorithm Mapping

```mermaid
graph LR
    subgraph "Environment-Algorithm Compatibility"
        FrozenLake["FrozenLake-v0"] --- DP["Dynamic Programming"]
        Blackjack["Blackjack-v0"] --- MC["Monte Carlo"]
        CliffWalking["CliffWalking-v0"] --- TD["Temporal-Difference"]
        MountainCar["MountainCar-v0"] --- DISC["Discretization"]
        Acrobot["Acrobot-v1"] --- TC["Tile Coding"]
        CartPole["Cartpole-v0"] --- HC["Hill Climbing"]
        CartPole --- REINFORCE["REINFORCE"]
        MountainCarContinuous["MountainCarContinuous-v0"] --- CEM["Cross-Entropy Method"]
        LunarLander["LunarLander-v2"] --- DQN["DQN"]
        Pendulum["Pendulum-v0"] --- DDPG["DDPG"]
        BipedalWalker["BipedalWalker-v2"] --- DDPG
    end
```

Sources: README.md

This document provides an overview of the reinforcement learning algorithms implemented in the repository. For specific implementation details, refer to the corresponding code directories and tutorials.

---

