<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Hands-on Reinforcement Learning (RL) course repository, which offers a progressive journey from basic to advanced reinforcement learning concepts. The course uses a hands-on approach, teaching practical RL implementations through a series of increasingly complex environments and algorithms.

The scope includes:
- Introduction to core RL concepts
- Implementation of tabular methods (Q-learning, SARSA)
- Function approximation approaches (Parametric Q-learning, Deep Q-learning)
- Policy-based methods (Policy Gradients)

For specific implementations, refer to the dedicated wiki pages for each environment:
- [Taxi Environment (Q-Learning)](#2)
- [Mountain Car Environment (SARSA)](#3)
- [Cart Pole Environment (Q-Learning)](#4)
- [Lunar Lander Environment (Policy Gradients)](#5)

For details about shared utilities and components, see [Common Components and Utilities](#6).

Sources: [README.md:19-44]()

## Course Structure and Learning Progression

### Course Progression Diagram

```mermaid
graph LR
    A["Introduction to RL"] --> B["01_taxi: Q-Learning"]
    B --> C["02_mountain_car: SARSA"]
    C --> D["03_cart_pole: Parametric Q-Learning & Deep Q-Learning"]
    D --> E["04_lunar_lander: Policy Gradients"]
```

The course follows a carefully structured progression:

1. **Introduction to RL**: Foundational concepts and terminology
2. **Taxi Environment (Q-Learning)**: Basic tabular Q-learning in a discrete environment
3. **Mountain Car Environment (SARSA)**: On-policy TD learning with SARSA
4. **Cart Pole Environment (Q-Learning)**: Function approximation with parametric and deep Q-learning
5. **Lunar Lander Environment (Policy Gradients)**: Policy-based methods for continuous action spaces

Each environment introduces new concepts while building upon previous knowledge, gradually increasing in complexity and sophistication.

Sources: [README.md:19-44]()

## Key Algorithms and Techniques

The course covers a comprehensive range of reinforcement learning algorithms:

| Environment | Algorithm | Key Techniques | Complexity |
|-------------|-----------|----------------|------------|
| Taxi | Q-Learning | Tabular methods, ε-greedy exploration | 🏆 Easy |
| Mountain Car | SARSA | On-policy TD learning | 🏆🏆 Medium |
| Cart Pole | Parametric & Deep Q-Learning | Function approximation, Neural networks | 🏆🏆 Medium |
| Lunar Lander | Policy Gradients | Policy optimization, Rewards-to-go | 🏆🏆🏆 Hard |

The progression shows the evolution from value-based methods (Q-learning, SARSA) to policy-based approaches (Policy Gradients), and from tabular representations to neural network function approximators.

Sources: [README.md:26-30]()

## System Architecture

### Core RL Architecture Pattern

```mermaid
graph TD
    subgraph "Environment-Agent Interaction"
        Env["gym.Env"] --> |"state_t"| Agent["Agent"]
        Agent --> |"action_t"| Env
        Env --> |"reward_t, state_t+1"| Agent
    end
    
    subgraph "Agent Types"
        Agent --- ValueBasedAgent["Value-Based Agents"]
        Agent --- PolicyBasedAgent["Policy-Based Agents"]
        
        ValueBasedAgent --- TabularQAgent["Tabular Q-Learning"]
        ValueBasedAgent --- ParamQAgent["Parametric Q-Learning"]
        ValueBasedAgent --- DeepQAgent["Deep Q-Network"]
        
        PolicyBasedAgent --- VPGAgent["Vanilla Policy Gradient"]
    end
    
    subgraph "Training Process"
        TrainLoop["training_loop()"] --> |"update"| Agent
        Agent --> |"performance"| Eval["evaluate()"]
        Eval --> |"metrics"| Viz["visualize_results()"]
    end
```

The repository implements a consistent architectural pattern across all environments:

1. **Environment-Agent Interaction**: Following the standard RL framework where the agent interacts with an environment by taking actions based on observed states and receiving rewards.

2. **Agent Types**:
   - Value-Based: Q-learning variations (tabular, parametric, deep)
   - Policy-Based: Policy gradient methods

3. **Training Process**: Standardized training loops, evaluation methods, and visualization techniques.

This consistent structure helps reinforce core RL concepts while allowing for specialized implementations across different problems.

Sources: [README.md:38-44]()

### Environment and Algorithm Implementation

```mermaid
graph TD
    subgraph "01_taxi"
        TaxiEnv["gym.make('Taxi-v3')"] --- QLearningAgent["QLearningAgent"]
        QLearningAgent --- QTable["q_table[state, action]"]
        QLearningAgent --- EpsilonGreedy["epsilon_greedy_policy()"]
    end
    
    subgraph "02_mountain_car"
        MCarEnv["gym.make('MountainCar-v0')"] --- SARSAAgent["SARSAAgent"]
        SARSAAgent --- DiscretizedStates["discretize_state()"]
        MCarEnv --- RandomAgent["RandomAgent"]
    end
    
    subgraph "03_cart_pole"
        CPoleEnv["gym.make('CartPole-v1')"] --- ParamQAgent["ParametricQAgent"]
        CPoleEnv --- DeepQAgent["DeepQAgent"]
        DeepQAgent --- QNetwork["QNetwork"]
        DeepQAgent --- ReplayBuffer["ReplayBuffer"]
        DeepQAgent --- OptunaOptimization["optimize_hyperparams()"]
    end
    
    subgraph "04_lunar_lander"
        LLanderEnv["gym.make('LunarLander-v2')"] --- PGAgent["PolicyGradientAgent"]
        PGAgent --- VanillaPG["train_vpg()"]
        VanillaPG --- PolicyNet["PolicyNetwork"]
        VanillaPG --- RewardsToGo["compute_rtg()"]
    end
```

The environments progress logically in complexity:

1. **Taxi**: Discrete state and action spaces, tabular solution
2. **Mountain Car**: Continuous state space (discretized), discrete action space
3. **Cart Pole**: Continuous state space, discrete action space, function approximation
4. **Lunar Lander**: Continuous state space, continuous action space, policy optimization

This progression allows students to gradually build their understanding and skills, with each environment introducing new challenges and techniques.

Sources: [README.md:26-44]()

## Complexity Progression

### Algorithm vs Environment Complexity

```mermaid
graph TD
    subgraph "Complexity Progression"
        Taxi["Taxi + Q-learning"] --> MountainCar["MountainCar + SARSA"]
        MountainCar --> CartPoleParam["CartPole + Parametric Q"]
        CartPoleParam --> CartPoleDeep["CartPole + Deep Q"]
        CartPoleDeep --> LunarLander["LunarLander + Policy Gradients"]
    end

    subgraph "Key Transitions"
        T1["Tabular → Function Approximation"]
        T2["Value-Based → Policy-Based"]
        T3["Discrete → Continuous Spaces"]
        T4["Simple → Complex Environments"]
    end

    Taxi -.- T1
    CartPoleDeep -.- T2
    MountainCar -.- T3
    CartPoleParam -.- T4
```

The course demonstrates a clear increase in both algorithm and environment complexity:

- Moving from tabular methods to function approximation
- Transitioning from value-based to policy-based methods
- Progressing from discrete to continuous state and action spaces
- Advancing from simple to more complex environment dynamics

This systematic progression ensures learners can build upon previous knowledge while gradually tackling more challenging concepts.

Sources: [README.md:26-30]()

## Learning Outcomes

By completing this course, learners will:

1. Understand the fundamental concepts of reinforcement learning
2. Implement and evaluate various RL algorithms
3. Apply RL techniques to increasingly complex environments
4. Develop skills in hyperparameter tuning and optimization
5. Gain experience with both value-based and policy-based methods
6. Build neural network function approximators for RL tasks

The course emphasizes hands-on implementation, providing practical experience with the theoretical concepts underlying modern reinforcement learning.

Sources: [README.md:19-36]()

## Development Environment

The repository is designed to be accessible for learners with various levels of experience. While deep learning knowledge is helpful, it's not required as the course provides sufficient context to understand how neural networks integrate with RL algorithms.

> "You do not need to know deep learning (DL) to follow along this course. I will give you enough context to get you familiar with DL philosophy and understand how it becomes a crucial ingredient in modern reinforcement learning."

Common utilities and components are shared across environments to reinforce core concepts and reduce redundancy. For more details on the development environment setup, see [Development Environment Setup](#6.2).

Sources: [README.md:33-36]()

---

