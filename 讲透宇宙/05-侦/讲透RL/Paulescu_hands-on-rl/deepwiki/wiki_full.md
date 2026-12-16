# Page: Overview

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

# Page: Course Structure and Progression

# Course Structure and Progression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/README.md](01_taxi/README.md)
- [01_taxi/requirements.txt](01_taxi/requirements.txt)
- [03_cart_pole/README.md](03_cart_pole/README.md)
- [03_cart_pole/requirements.txt](03_cart_pole/requirements.txt)
- [04_lunar_lander/README.md](04_lunar_lander/README.md)
- [04_lunar_lander/requirements.txt](04_lunar_lander/requirements.txt)
- [04_lunar_lander/saved_agents/readme.md](04_lunar_lander/saved_agents/readme.md)
- [04_lunar_lander/tensorboard_logs/readme.md](04_lunar_lander/tensorboard_logs/readme.md)
- [README.md](README.md)

</details>



This document outlines the progressive learning path of the Hands-on Reinforcement Learning course, showing how it methodically advances from basic to advanced reinforcement learning algorithms while solving increasingly complex environments. For information about specific environments and algorithms, see the corresponding wiki pages: [Taxi Environment (Q-Learning)](#2), [Mountain Car Environment (SARSA)](#3), [Cart Pole Environment (Q-Learning)](#4), and [Lunar Lander Environment (Policy Gradients)](#5).

## Overview of Course Progression

The course follows a carefully structured progression path, introducing more sophisticated reinforcement learning concepts with each new environment:

```mermaid
graph LR
    A["Introduction to RL"] --> B["Taxi: Q-Learning\n(Discrete state/action space)"]
    B --> C["Mountain Car: SARSA\n(Continuous state space)"]
    C --> D["Cart Pole: Q-Learning\n(Function approximation)"]
    D --> E["Lunar Lander: Policy Gradients\n(Advanced control)"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:26-29](), [README.md:40-44]()

## Learning Path Complexity

The curriculum deliberately increases in complexity across two dimensions: environment difficulty and algorithm sophistication. This quadrant chart illustrates how the course progresses from simple tabular methods in discrete environments to neural network approximators in complex continuous environments:

```mermaid
quadrantChart
    title "Algorithm Complexity vs Environment Complexity"
    x-axis "Environment Complexity" --> 
    y-axis "Algorithm Complexity" -->
    quadrant-1 "Advanced RL"
    quadrant-2 "Complex Environments"
    quadrant-3 "Basic RL"
    quadrant-4 "Algorithm Innovation"
    "Taxi + Q-learning": [0.2, 0.25]
    "MountainCar + SARSA": [0.4, 0.35]
    "CartPole + Parametric Q": [0.6, 0.6]
    "CartPole + Deep Q": [0.65, 0.8]
    "LunarLander + Policy Gradients": [0.9, 0.7]
```

Sources: [README.md:26-36]()

## Module Components and Organization

Each module in the course follows a consistent organizational pattern while introducing new concepts:

```mermaid
graph TD
    subgraph "Common Module Structure"
        E["Environment Exploration"] --> B["Random Agent Baseline"]
        B --> A["Algorithm Implementation"]
        A --> T["Training & Evaluation"]
        T --> H["Hyperparameter Analysis"]
        H --> HW["Homework Assignments"]
    end
    
    subgraph "Algorithm Progression"
        Q["Tabular Q-Learning\n(01_taxi)"] --> S["SARSA\n(02_mountain_car)"]
        S --> PQ["Parametric Q-Learning\n(03_cart_pole)"]
        PQ --> DQ["Deep Q-Learning\n(03_cart_pole)"]
        DQ --> PG["Policy Gradients\n(04_lunar_lander)"]
    end
```

Sources: [01_taxi/README.md:83-87](), [03_cart_pole/README.md:84-99](), [04_lunar_lander/README.md:75-78]()

## Detailed Environment and Algorithm Mapping

The following table shows the detailed mapping between environments, algorithms, and key concepts covered in each module:

| Module | Environment | Algorithm | Key Concepts | Difficulty |
|--------|------------|-----------|-------------|------------|
| 01_taxi | Taxi-v3 | Q-Learning | Tabular Q-table, Discrete state/action spaces, Exploration-exploitation | 🏆 Easy |
| 02_mountain_car | MountainCar-v0 | SARSA | On-policy learning, Continuous state discretization | 🏆 Medium |
| 03_cart_pole (Part 1) | CartPole-v1 | Parametric Q-Learning | Linear function approximation, Feature engineering | 🏆🏆 Medium |
| 03_cart_pole (Part 2) | CartPole-v1 | Deep Q-Learning | Neural networks, Experience replay | 🏆🏆 Medium |
| 03_cart_pole (Part 3) | CartPole-v1 | Hyperparameter Search | Optuna, MLflow tracking | 🏆🏆🏆 Hard |
| 04_lunar_lander | LunarLander-v2 | Policy Gradients | Policy networks, REINFORCE algorithm, Rewards-to-go | 🏆🏆🏆 Hard |

Sources: [README.md:26-29](), [01_taxi/README.md:22-23](), [03_cart_pole/README.md:25-33](), [04_lunar_lander/README.md:18-20]()

## Environment and Algorithm Components

Each environment introduces specific components that build on previous knowledge while adding new complexity:

```mermaid
graph TD
    subgraph "01_taxi"
        Tax["Taxi-v3 Environment"] --- QLearn["Q-Learning Algorithm"]
        QLearn --- QTable["Q-Table Implementation"]
        QLearn --- EpsGreedy["Epsilon-Greedy Exploration"]
        QLearn --- HPAnalysis["Hyperparameter Analysis\n(alpha, gamma)"]
    end
    
    subgraph "02_mountain_car"
        MC["MountainCar-v0"] --- SARSA["SARSA Algorithm"]
        SARSA --- StateDisc["State Discretization"]
        MC --- TrainEval["Training/Evaluation Loops"]
    end
    
    subgraph "03_cart_pole"
        CP["CartPole-v1"] --- ParaQ["Parametric Q-Learning"]
        CP --- DeepQ["Deep Q-Learning"]
        ParaQ --- Linear["Linear Function Approximation"]
        DeepQ --- Neural["Neural Network Implementation"]
        DeepQ --- HyperOpt["Hyperparameter Optimization"]
        HyperOpt --- Optuna["Optuna Framework"]
        HyperOpt --- MLflow["MLflow Tracking"]
        HyperOpt --- TensorBoard["TensorBoard Monitoring"]
    end
    
    subgraph "04_lunar_lander"
        LL["LunarLander-v2"] --- PG["Policy Gradients"]
        PG --- VPG["Vanilla Policy Gradient"]
        VPG --- RTG["Rewards-to-Go Technique"]
        VPG --- PolicyNet["Policy Network Architecture"]
    end
    
    Tax --> MC
    MC --> CP
    CP --> LL
```

Sources: [01_taxi/README.md:83-87](), [03_cart_pole/README.md:84-99](), [04_lunar_lander/README.md:75-78]()

## Technical Requirements Progression

As the course progresses, the technical requirements and dependencies also evolve to support more advanced techniques:

| Module | Key Dependencies | Technical Features |
|--------|-----------------|-------------------|
| 01_taxi | NumPy, Gym | Basic data structures |
| 02_mountain_car | NumPy, Gym | State discretization |
| 03_cart_pole | NumPy, Gym, PyTorch, Optuna, MLflow | Neural networks, hyperparameter optimization |
| 04_lunar_lander | NumPy, Gym, PyTorch, TensorBoard | Policy networks, gradient-based optimization |

Sources: [01_taxi/requirements.txt:55](), [03_cart_pole/requirements.txt:76-138](), [04_lunar_lander/requirements.txt:60-107]()

## Training and Evaluation Architecture

All modules follow a common architecture pattern for agent training and evaluation, with increasing complexity in the agent implementations:

```mermaid
graph TD
    subgraph "Common RL Architecture"
        E["Environment"] -->|"state"| A["Agent"]
        A -->|"action"| E
        E -->|"reward, next_state"| A
    end
    
    subgraph "Agent Hierarchy"
        BaseA["Base Agent Interface"]
        
        BaseA --> RandomA["Random Agent\n(Baseline in all modules)"]
        BaseA --> QA["Q Agents"]
        BaseA --> PA["Policy Agents"]
        
        QA --> TabularQ["Tabular Q-Agent\n(01_taxi)"]
        QA --> SARSAA["SARSA Agent\n(02_mountain_car)"]
        QA --> LinearQ["Linear Q-Agent\n(03_cart_pole)"]
        QA --> DeepQ["Deep Q-Agent\n(03_cart_pole)"]
        
        PA --> VPG["Vanilla Policy Gradient Agent\n(04_lunar_lander)"]
    end
    
    subgraph "Training & Evaluation Flow"
        Train["Training Loop"] -->|"updates"| BaseA
        BaseA -->|"performance"| Eval["Evaluation"]
        Eval -->|"metrics"| Visual["Visualization/Logging"]
    end
```

Sources: [01_taxi/README.md:83-87](), [03_cart_pole/README.md:84-99](), [04_lunar_lander/README.md:75-78]()

## Notebook Progression Structure

Each module includes a series of Jupyter notebooks that guide the learner through a consistent learning flow:

1. **Environment Exploration**: Understanding the problem space
2. **Random Agent Baseline**: Establishing performance benchmarks
3. **Algorithm Implementation**: Core reinforcement learning concepts
4. **Hyperparameter Analysis**: Fine-tuning and optimization
5. **Homework Assignments**: Practical application of learned concepts

This structure provides a systematic way to build understanding from basic concepts to advanced techniques.

Sources: [01_taxi/README.md:83-87](), [03_cart_pole/README.md:84-99](), [04_lunar_lander/README.md:75-78]()

## Development Environment Consistency

Despite increasing complexity, each module maintains a consistent development environment setup process:

1. Clone repository
2. Create virtual environment
3. Install dependencies
4. Set Python path
5. Launch Jupyter notebooks

This consistency allows learners to focus on the reinforcement learning concepts rather than environment configuration.

Sources: [01_taxi/README.md:28-73](), [03_cart_pole/README.md:36-80](), [04_lunar_lander/README.md:28-71]()

## Conclusion

The course structure provides a systematic and progressive approach to learning reinforcement learning, starting from fundamental concepts with tabular methods and gradually introducing more advanced techniques like function approximation and policy-based methods. Each module builds upon the knowledge gained in previous modules while introducing new algorithms and environments with increasing complexity.

---

# Page: Taxi Environment (Q-Learning)

# Taxi Environment (Q-Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/README.md](01_taxi/README.md)
- [01_taxi/notebooks/00_environment.ipynb](01_taxi/notebooks/00_environment.ipynb)
- [01_taxi/notebooks/01_random_agent_baseline.ipynb](01_taxi/notebooks/01_random_agent_baseline.ipynb)
- [01_taxi/notebooks/04_homework.ipynb](01_taxi/notebooks/04_homework.ipynb)
- [01_taxi/requirements.txt](01_taxi/requirements.txt)

</details>



## Purpose

This document describes the Taxi-v3 environment from OpenAI Gym and the Q-learning implementation that serves as the first practical module in the hands-on-rl course. This is the foundational reinforcement learning module that introduces tabular Q-learning in a discrete state and action space before progressing to more complex environments and algorithms. For subsequent modules like Mountain Car with SARSA algorithm, see [Mountain Car Environment (SARSA)](#3).

## Environment Overview

The Taxi-v3 environment simulates a taxi navigating a 5×5 grid to pick up and drop off passengers at designated locations.

**Taxi Environment Structure**
```mermaid
graph TD
    state["500 Discrete States"] --- actions
    actions["6 Possible Actions"] --- rewards
    rewards["-1, -10, 20"] --- terminal["Episode Termination"]
    
    taxirow["Taxi Row Position"] --- state
    taxicol["Taxi Column Position"] --- state
    passloc["Passenger Location"] --- state
    destloc["Destination Location"] --- state
    
    action0["0: Move South"] --- actions
    action1["1: Move North"] --- actions
    action2["2: Move East"] --- actions
    action3["3: Move West"] --- actions
    action4["4: Pickup Passenger"] --- actions
    action5["5: Dropoff Passenger"] --- actions
    
    reward1["-1: Per Step Penalty"] --- rewards
    reward2["-10: Invalid Action Penalty"] --- rewards
    reward3["20: Successful Dropoff"] --- rewards
```

Sources: [01_taxi/notebooks/00_environment.ipynb:52-120]()

### State Space

The environment has 500 discrete states represented as integers from 0 to 499, combining:
- Taxi's row and column position (5×5 grid)
- Passenger's location (4 possible pickup locations or inside the taxi)
- Destination location (4 possible dropoff locations)

```python
print("State Space {}".format(env.observation_space))
# Output: State Space Discrete(500)
```

### Action Space

The agent can perform 6 discrete actions:
- 0: Move south
- 1: Move north
- 2: Move east
- 3: Move west
- 4: Pickup passenger
- 5: Dropoff passenger

```python
print("Action Space {}".format(env.action_space))
# Output: Action Space Discrete(6)
```

### Reward Structure

The environment provides the following rewards:
- -1 for each timestep (encouraging quick completion)
- -10 for invalid actions (e.g., trying to pickup when no passenger is present)
- +20 for successfully delivering the passenger to the destination

Sources: [01_taxi/notebooks/00_environment.ipynb:75-170]()

## Q-Learning Implementation

The implementation uses tabular Q-learning, with a Q-table storing action values for each state-action pair.

**Q-Learning Algorithm Flow**
```mermaid
flowchart TD
    init["Initialize Q-table with zeros"] --> selecta
    selecta["Select action using ε-greedy policy"] --> takea
    takea["Take action, observe reward and next state"] --> update
    update["Update Q-value using Bellman equation"] --> terminal
    terminal{"Episode terminated?"}
    terminal -- "No" --> selecta
    terminal -- "Yes" --> newep["Start new episode"]
    newep --> selecta
    
    bellman["Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]"]
```

### Key Algorithm Components

1. **Q-Table**: A 2D array with dimensions (500 states × 6 actions)
2. **ε-greedy Policy**: Balance between exploration and exploitation
   - With probability ε: choose a random action (exploration)
   - With probability 1-ε: choose the action with the highest Q-value (exploitation)
3. **Bellman Equation**: Used to update Q-values based on rewards and future expected returns
   - Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]
   - Where:
     - α (alpha): Learning rate
     - γ (gamma): Discount factor
     - r: Reward
     - max Q(s',a'): Maximum Q-value for the next state

### Agent-Environment Interaction

**Agent-Environment Interaction**
```mermaid
sequenceDiagram
    participant agent as "QAgent"
    participant env as "Taxi-v3 Environment"
    
    agent->>env: Initialize environment
    loop For each episode
        env->>agent: Initial state s
        loop Until terminal state
            agent->>agent: Select action a using ε-greedy
            agent->>env: Take action a
            env->>agent: Return reward r, next state s'
            agent->>agent: Update Q-table
            Note over agent: Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]
            agent->>agent: s ← s'
        end
    end
    agent->>agent: Return learned Q-table
```

## Random Agent Baseline

A `RandomAgent` class is implemented as a baseline to compare performance. This agent selects actions randomly regardless of the state.

```python
class RandomAgent:
    def __init__(self, env):
        self.env = env

    def get_action(self, state) -> int:
        # The state is not used - the agent acts randomly
        return self.env.action_space.sample()
```

The baseline evaluation showed:
- Average steps to complete ride: ~2400
- Average penalties per ride: ~777

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:79-100](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:227-251]()

## Performance Evaluation

The implementation includes metrics to evaluate agent performance:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Timesteps per episode | Number of steps needed to complete the task | Lower is better |
| Penalties per episode | Number of invalid actions | Lower is better |
| Success rate | Percentage of episodes completed successfully | Higher is better |

Performance is evaluated over multiple runs to account for variance in stochastic environments.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:141-162](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:246-251]()

## Hyperparameter Analysis

The implementation includes analysis of how hyperparameters affect learning performance.

**Hyperparameter Analysis Structure**
```mermaid
graph TD
    alpha["Learning Rate (α)"] --> performance["Agent Performance"]
    gamma["Discount Factor (γ)"] --> performance
    epsilon["Exploration Rate (ε)"] --> performance
    
    performance --> metric1["Average Timesteps per Episode"]
    performance --> metric2["Average Penalties per Episode"]
    performance --> metric3["Success Rate"]
    
    method1["Grid Search"] --> result1["Optimal Parameters"]
    method2["Multiple Training Runs"] --> result2["Performance Variance"]
```

### Key Hyperparameters

| Hyperparameter | Description | Typical Values |
|----------------|-------------|----------------|
| Learning Rate (α) | Controls how much new information overrides old information | 0.1 to 0.4 |
| Discount Factor (γ) | Determines the importance of future rewards | 0.8 to 0.99 |
| Exploration Rate (ε) | Controls the exploration-exploitation tradeoff | 0.1 to 1.0 (often decaying) |

The notebook `03_q_agent_hyperparameters_analysis.ipynb` demonstrates how to systematically analyze these hyperparameters and their impact on learning performance.

### Training Interface

The training interface allows running experiments with different hyperparameter settings. This facilitates systematic analysis to find optimal parameter combinations.

1. **Learning Rate (α)**:
   - Too high: Unstable learning, may not converge
   - Too low: Slow learning

2. **Discount Factor (γ)**:
   - Low values: Focus on immediate rewards
   - High values: Focus on long-term rewards

3. **Exploration Rate (ε)**:
   - High values: More exploration
   - Low values: More exploitation
   - Common approach: Start high and decay over time

## Conclusion

The Taxi environment with Q-learning implementation serves as a foundational example for understanding reinforcement learning basics. This module demonstrates:

1. How to interface with an OpenAI Gym environment
2. Implementation of tabular Q-learning
3. The exploration-exploitation tradeoff
4. Hyperparameter tuning
5. Performance evaluation and comparison against a baseline

In the next module ([Mountain Car Environment (SARSA)](#3)), these concepts are extended to the SARSA algorithm in a continuous state space environment.

Sources: [01_taxi/README.md:19-25]()

---

# Page: Random Agent Baseline

# Random Agent Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/notebooks/00_environment.ipynb](01_taxi/notebooks/00_environment.ipynb)
- [01_taxi/notebooks/01_random_agent_baseline.ipynb](01_taxi/notebooks/01_random_agent_baseline.ipynb)
- [01_taxi/notebooks/04_homework.ipynb](01_taxi/notebooks/04_homework.ipynb)

</details>



## Purpose and Scope

This document describes the Random Agent implementation in the Taxi-v3 environment, which serves as a performance baseline for reinforcement learning algorithms. The Random Agent represents the simplest possible approach to the problem - selecting actions completely at random without considering the environment state. This baseline helps quantify the difficulty of the Taxi environment and provides a reference point against which more sophisticated algorithms like Q-Learning (covered in [Q-Learning Implementation](#2.2)) can be compared.

## The Taxi-v3 Environment Context

Before diving into the Random Agent, we need to understand the environment in which it operates.

```mermaid
flowchart LR
    subgraph "Taxi-v3 Environment"
        E["env = gym.make('Taxi-v3')"]
        AS["Action Space
        Discrete(6)"]
        SS["State Space
        Discrete(500)"]
        R["Rewards
        +20: successful dropoff
        -10: illegal pickup/dropoff
        -1: other actions"]
    end
    
    E --> AS
    E --> SS
    E --> R
```

The Taxi-v3 environment is a grid world where:
- A taxi must navigate to pick up a passenger at one of 4 locations
- The taxi must then navigate to the passenger's destination (one of the same 4 locations)
- The taxi must successfully pickup and dropoff the passenger to complete an episode

Sources: [01_taxi/notebooks/00_environment.ipynb:59-68](), [01_taxi/notebooks/00_environment.ipynb:104-120]()

## Random Agent Implementation

The Random Agent implements a simple strategy: ignore the current state and choose actions uniformly at random from the available action space.

```mermaid
classDiagram
    class RandomAgent {
        +env
        +get_action(state) : int
    }
    
    note for RandomAgent "Selects actions randomly
    regardless of state"
```

The implementation is straightforward:

```
class RandomAgent:
    def __init__(self, env):
        self.env = env

    def get_action(self, state) -> int:
        return self.env.action_space.sample()
```

The `get_action` method accepts a state parameter to maintain a consistent API with other agent implementations, but it does not actually use this information when deciding which action to take.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:80-100]()

## Agent-Environment Interaction

The following diagram shows how the Random Agent interacts with the Taxi-v3 environment:

```mermaid
sequenceDiagram
    participant A as "RandomAgent"
    participant E as "Taxi-v3 Environment"
    
    E->>E: reset()
    E->>A: state
    loop until done
        A->>A: get_action(state)
        Note over A: Ignores state, returns random action
        A->>E: action
        E->>E: step(action)
        E->>A: next_state, reward, done, info
    end
```

In this interaction:
1. The environment is reset to initialize a new episode
2. The agent receives the initial state
3. The agent selects a random action, ignoring the state
4. The environment processes the action and returns the next state, reward, done flag, and info
5. Steps 3-4 repeat until the episode is complete (done=True)

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:127-162]()

## Performance Evaluation

To evaluate the Random Agent's performance, multiple episodes were run, and two key metrics were measured:

1. **Timesteps to complete ride**: The number of actions required to successfully complete an episode
2. **Penalties**: The number of incorrect pickup/dropoff attempts during an episode

### Single Episode Visualization

A sample episode was visualized to demonstrate the random agent's behavior. The agent took 1,420 timesteps and incurred 466 penalties before successfully completing the ride.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:111-163](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:191-206]()

### Multiple Episodes Performance

To get a more representative view of performance, 100 episodes were run, and the results were plotted:

```mermaid
xychart-beta
    title "Random Agent Performance"
    x-axis "Episode"
    y-axis "Value" 
    line [2402, 2350, 2500, 1800, 2600, 2100, 2400, 2300]
    annotation "Average: ~2400 steps per episode"
```

The evaluation revealed:

| Metric | Average Value |
|--------|---------------|
| Steps to complete a ride | 2,402.38 |
| Penalties per ride | 777.18 |

These metrics highlight the inefficiency of random action selection, as the agent needs thousands of steps to complete what an optimal policy could achieve in far fewer actions.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:239-268](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:2049-2051]()

## Significance as a Baseline

The Random Agent's performance serves several important purposes:

1. **Difficulty Gauge**: It helps quantify how challenging the Taxi environment is without any intelligent decision-making
2. **Improvement Measurement**: Any RL algorithm should significantly outperform this baseline, with the margin of improvement indicating the algorithm's effectiveness
3. **Sanity Check**: If a learning algorithm performs worse than random, it suggests implementation errors

```mermaid
graph TD
    subgraph "Performance Spectrum"
        R["RandomAgent
        ~2400 steps/episode"]
        Q["Q-Learning Agent
        To be implemented"]
        O["Optimal Policy
        Theoretical minimum"]
    end
    
    R --> |"Improvement"| Q
    Q --> |"Improvement"| O
    
    style R stroke-width:2px
    style Q stroke-width:1px
    style O stroke-width:1px
```

This baseline establishes the "floor" of performance in the Taxi environment. Any learning algorithm should aim to significantly improve upon these metrics, moving toward an optimal policy that minimizes both steps and penalties.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:16-22]()

## Implementation Considerations

When implementing your own random baseline:

1. Always ensure the agent follows the same API that more complex agents will use
2. Record enough episodes to get statistically meaningful performance metrics
3. Consider not just average performance but also variance across episodes
4. Use the baseline as a sanity check for more complex implementations

The random baseline is particularly valuable in the educational context of this repository, as it demonstrates the need for more sophisticated approaches that can learn from experience rather than acting randomly.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:244-267]()

---

# Page: Q-Learning Implementation

# Q-Learning Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/notebooks/02_q_agent.ipynb](01_taxi/notebooks/02_q_agent.ipynb)
- [01_taxi/pyproject.toml](01_taxi/pyproject.toml)
- [01_taxi/src/loops.py](01_taxi/src/loops.py)

</details>



This document details the implementation of Q-learning in the Taxi-v3 environment, which serves as the foundational reinforcement learning algorithm in this repository. The implementation uses a tabular approach to store and update Q-values, providing a concrete introduction to reinforcement learning concepts. For details on the random agent used as a baseline for comparison, see [Random Agent Baseline](#2.1).

## Q-Learning Algorithm Overview

Q-learning is a value-based reinforcement learning algorithm that learns the expected utility (Q-value) of taking a specific action in a specific state. As a model-free algorithm, it doesn't require a model of the environment to learn optimal behaviors.

```mermaid
flowchart TD
    A["Initialize Q-table"] --> B["Select Action: ε-greedy policy"]
    B --> C["Execute action, observe reward and next state"]
    C --> D["Update Q-value using Q-learning formula"]
    D --> E["Move to next state"]
    E --> F{"Episode done?"}
    F -->|"No"| B
    F -->|"Yes"| G["Start new episode"]
    G --> B
```

Sources: [01_taxi/notebooks/02_q_agent.ipynb:89-116](), [01_taxi/notebooks/02_q_agent.ipynb:162-199]()

The core of Q-learning is the value update rule:

Q(s, a) ← Q(s, a) + α [r + γ max<sub>a'</sub> Q(s', a') - Q(s, a)]

Where:
- Q(s, a): Q-value for state s and action a
- α: Learning rate
- r: Reward received
- γ: Discount factor
- s': Next state
- a': Any possible action from next state

## QAgent Implementation

The Q-learning algorithm is implemented through the `QAgent` class, which maintains a Q-table and provides methods for action selection and value updates.

```mermaid
classDiagram
    class QAgent {
        Q-table: numpy array[n_states, n_actions]
        alpha: learning rate
        gamma: discount factor
        +__init__(env, alpha, gamma)
        +get_action(state): action
        +update_parameters(state, action, reward, next_state)
    }
```

### Q-Table Structure

The Q-table is the core component of the QAgent, storing the expected future rewards for each state-action pair.

```mermaid
flowchart TD
    A["Q-table (n_states × n_actions numpy array)"] --> B["Row: State (0 to 499)"]
    A --> C["Column: Action (0 to 5)"]
    B --> D["Each cell: Q[state, action] = expected future reward"]
    C --> D
```

Sources: [01_taxi/notebooks/02_q_agent.ipynb:89-116]()

### Key Methods

The QAgent class contains two primary methods:

1. **get_action()** - Selects the action with the highest Q-value for a given state
2. **update_parameters()** - Updates Q-values using the Q-learning formula

The Q-agent initialization and core methods are implemented as follows:

```python
# Initialization
self.q_table = np.zeros([env.observation_space.n, env.action_space.n])
self.alpha = alpha  # learning rate
self.gamma = gamma  # discount factor

# Action selection
def get_action(self, state):
    return np.argmax(self.q_table[state])

# Q-value update
def update_parameters(self, state, action, reward, next_state):
    old_value = self.q_table[state, action]
    next_max = np.max(self.q_table[next_state])
    new_value = old_value + self.alpha * (reward + self.gamma * next_max - old_value)
    self.q_table[state, action] = new_value
```

Sources: [01_taxi/notebooks/02_q_agent.ipynb:89-116]()

## Training Process

The agent is trained through repeated interactions with the environment over multiple episodes. The training process uses an epsilon-greedy strategy for action selection, balancing exploration and exploitation.

```mermaid
flowchart TD
    A["Training Loop"] --> B["For each episode:"]
    B --> C["Reset environment"]
    C --> D["For each step until episode ends:"]
    D --> E{"Random < epsilon?"}
    E -->|"Yes"| F["Random action (Explore)"]
    E -->|"No"| G["Best action from Q-table (Exploit)"]
    F --> H["Take action, observe reward and next state"]
    G --> H
    H --> I["Update Q-value"]
    I --> J["Update metrics (timesteps, penalties)"]
    J --> K{"Episode done?"}
    K -->|"No"| D
    K -->|"Yes"| L["Record episode statistics"]
```

Sources: [01_taxi/notebooks/02_q_agent.ipynb:162-199](), [01_taxi/src/loops.py:9-54]()

### Training Implementation

The training is implemented using a loop that:
1. Resets the environment at the start of each episode
2. Selects actions using epsilon-greedy policy
3. Updates Q-values based on observed rewards and transitions
4. Records performance metrics

The key training hyperparameters used in the implementation:
- Number of episodes: 10,000
- Exploration rate (epsilon): 0.1

## Evaluation Process

After training, the agent is evaluated to measure its performance. During evaluation, the agent primarily uses its learned policy but may still explore with a low probability.

```mermaid
flowchart TD
    A["Evaluation Process"] --> B["For each evaluation episode:"]
    B --> C["Reset environment"]
    C --> D["For each step until episode ends:"]
    D --> E{"Random < epsilon?"}
    E -->|"Yes"| F["Random action (Small exploration)"]
    E -->|"No"| G["Best action from Q-table (Exploit)"]
    F --> H["Take action, observe reward and next state"]
    G --> H
    H --> I["Record state, action, reward"]
    I --> J{"Episode done?"}
    J -->|"No"| D
    J -->|"Yes"| K["Compute performance metrics"]
```

Sources: [01_taxi/src/loops.py:57-118]()

## Key Hyperparameters

The Q-learning implementation uses three main hyperparameters that significantly affect the learning process:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| alpha (α) | 0.1 | Learning rate - controls how much new information overrides old information |
| gamma (γ) | 0.6 | Discount factor - determines the importance of future rewards |
| epsilon (ε) | 0.1 | Exploration rate - probability of selecting a random action |

Sources: [01_taxi/notebooks/02_q_agent.ipynb:127-133]()

## System Integration

The Q-Agent implementation fits within the broader system architecture of the repository, providing a foundation for more complex reinforcement learning approaches in later modules.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Hands-on RL"]
        A --> B["01_taxi: Q-Learning"]
        A --> C["02_mountain_car: SARSA"]
        A --> D["03_cart_pole: Deep Q-Learning"]
        A --> E["04_lunar_lander: Policy Gradients"]
    end

    subgraph "01_taxi Module"
        B --> F["Random Agent"]
        B --> G["QAgent"]
        B --> H["Hyperparameter Analysis"]
        
        G --> I["Q-table"]
        G --> J["Training Loop"]
        G --> K["Evaluation"]
    end
```

The Q-learning implementation serves as an educational starting point for understanding value-based reinforcement learning methods, which are expanded upon in subsequent environments with increasing complexity.

Sources: [01_taxi/notebooks/02_q_agent.ipynb:89-116](), [01_taxi/src/loops.py:9-118]()

---

# Page: Hyperparameter Analysis

# Hyperparameter Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb](01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb)
- [01_taxi/src/__init__.py](01_taxi/src/__init__.py)
- [01_taxi/src/q_agent.py](01_taxi/src/q_agent.py)
- [01_taxi/src/random_agent.py](01_taxi/src/random_agent.py)

</details>



## Purpose and Scope

This document explains the systematic analysis of hyperparameters in Q-learning algorithms, specifically focusing on the Taxi-v3 environment. It examines how the learning rate (`alpha`) and discount factor (`gamma`) impact the agent's learning performance and behavior. This analysis serves as a foundation for understanding hyperparameter sensitivity in reinforcement learning algorithms.

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:1-22]()

## Introduction to Hyperparameters in Q-Learning

Reinforcement learning agents are highly sensitive to hyperparameter settings. In the Taxi environment, our Q-learning agent's performance depends critically on two key hyperparameters:

1. **Learning Rate (alpha)**: Controls how much new information overwrites existing knowledge
2. **Discount Factor (gamma)**: Determines how much the agent values future rewards compared to immediate ones

The Q-agent implements these hyperparameters in its update equation, where they directly affect how the agent learns from experience.

```mermaid
flowchart LR
    subgraph "QAgent Update Equation"
        A["Old Q-Value"] --> |"weighted by (1-alpha)"| C["New Q-Value"]
        B["Reward + gamma * max(next state Q-values)"] --> |"weighted by alpha"| C
    end
```

Sources: [01_taxi/src/q_agent.py:6-14](), [01_taxi/src/q_agent.py:21-27]()

## Hyperparameter Roles in the Q-Learning Algorithm

The hyperparameters are incorporated into the Q-learning update formula in the `QAgent` class:

```mermaid
flowchart TD
    A["Q(s,a)"] -->|"Update"| B["Q(s,a) = (1-α) * Q(s,a) + α * (reward + γ * max Q(s',a'))"]
    
    subgraph "Hyperparameter Impacts"
        C["α (alpha) - Learning Rate 
        Controls adaptation speed"]
        D["γ (gamma) - Discount Factor
        Balances immediate vs. future rewards"]
    end
    
    C -->|"Affects"| B
    D -->|"Affects"| B
```

In the code implementation:
- Learning rate (`alpha`) is applied in the update equation to balance old and new information
- Discount factor (`gamma`) is multiplied by the maximum Q-value of the next state

Sources: [01_taxi/src/q_agent.py:21-27]()

## Experimental Setup

The notebook sets up a systematic analysis of hyperparameter combinations:

```mermaid
flowchart TD
    A["Initialize Taxi-v3 Environment"] --> B["Define Hyperparameter Sets"]
    B --> C["alpha values: 0.01, 0.1, 1.0"]
    B --> D["gamma values: 0.1, 0.6, 0.9"]
    C --> E["Create QAgent for each 
    alpha-gamma combination"]
    D --> E
    E --> F["Train each agent for 
    1000 episodes"]
    F --> G["Record timesteps and 
    penalties for analysis"]
```

The experiment tests 9 different combinations (3 alpha values × 3 gamma values) to understand how these hyperparameters interact and affect performance.

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:63-73](), [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:93-99]()

## Data Collection and Analysis Process

For each hyperparameter combination, the notebook:

1. Creates a new `QAgent` instance with the specific alpha and gamma values
2. Trains the agent for 1,000 episodes
3. Records timesteps (steps needed to complete the task) and penalties for each episode
4. Collects results in a dataframe for visualization and comparison

```mermaid
flowchart LR
    subgraph "Per Combination Loop"
        A["Initialize QAgent with 
        specific alpha & gamma"] --> B["Train for 1000 episodes"]
        B --> C["Collect metrics:
        - timesteps
        - penalties"]
        C --> D["Store results with
        hyperparameter labels"]
    end
    D --> E["Consolidated DataFrame
    for all combinations"]
    E --> F["Visualization and
    Performance Analysis"]
```

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:110-281]()

## Impact on Learning Performance

The primary metric analyzed is the number of timesteps required to complete the taxi task. The hyperparameter combinations show distinct learning patterns:

| Alpha value | Gamma value | Learning characteristics |
|-------------|-------------|--------------------------|
| Low (0.01)  | Low (0.1)   | Slow learning, gradual improvement |
| Low (0.01)  | High (0.9)  | Slower convergence but potentially better long-term policy |
| High (1.0)  | Low (0.1)   | Fast initial learning but may be unstable |
| High (1.0)  | High (0.9)  | Potentially volatile learning with focus on long-term rewards |
| Medium (0.1)| Medium (0.6)| Balanced approach to learning speed and stability |

The results demonstrate that no single combination is universally best - the optimal settings depend on the specific goals:
- Faster learning vs. better final policy
- Exploration vs. exploitation balance
- Stability vs. adaptability

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:284-304]()

## Hyperparameter Influence Mechanisms

The hyperparameters affect the agent's learning through specific mechanisms:

```mermaid
flowchart TD
    subgraph "Alpha (Learning Rate) Effects"
        A1["Low Alpha (0.01)"] --> B1["Slow learning
        Stable but requires many episodes"]
        A2["Medium Alpha (0.1)"] --> B2["Balanced learning
        Good compromise of speed & stability"]
        A3["High Alpha (1.0)"] --> B3["Fast learning
        May oscillate or be unstable"]
    end
    
    subgraph "Gamma (Discount Factor) Effects"
        C1["Low Gamma (0.1)"] --> D1["Immediate rewards prioritized
        Shorter-term thinking"]
        C2["Medium Gamma (0.6)"] --> D2["Balanced time horizon
        Moderate planning ahead"]
        C3["High Gamma (0.9)"] --> D3["Future rewards prioritized
        Longer-term planning"]
    end
```

Sources: [01_taxi/src/q_agent.py:21-27](), [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:93-99]()

## Code Implementation Details

The `QAgent` class receives and stores the hyperparameters during initialization:

```python
def __init__(self, env, alpha, gamma):
    self.env = env
    # table with q-values: n_states * n_actions
    self.q_table = np.zeros([env.observation_space.n, env.action_space.n])
    # hyper-parameters
    self.alpha = alpha
    self.gamma = gamma
```

And applies them in the update formula:

```python
def update_parameters(self, state, action, reward, next_state):
    old_value = self.q_table[state, action]
    next_max = np.max(self.q_table[next_state])
    
    new_value = (1 - self.alpha) * old_value + self.alpha * (reward + self.gamma * next_max)
    self.q_table[state, action] = new_value
```

Sources: [01_taxi/src/q_agent.py:6-14](), [01_taxi/src/q_agent.py:21-27]()

## Practical Implications for Agent Training

The hyperparameter analysis provides several practical insights for Q-learning implementation:

1. **Learning Rate (alpha)**:
   - Higher values (closer to 1.0) lead to faster learning but may cause instability
   - Lower values (closer to 0.01) produce more stable learning but require more episodes
   - A moderate value around 0.1 often provides a good balance

2. **Discount Factor (gamma)**:
   - Higher values (0.9) make the agent consider long-term consequences, beneficial for complex tasks
   - Lower values (0.1) focus on immediate rewards, which may be better for simple tasks
   - Medium values (0.6) balance short and long-term planning

3. **Interaction Effects**:
   - Alpha and gamma have interactive effects - their optimal values are interdependent
   - For exploration-heavy scenarios, lower alpha with higher gamma often works well
   - For exploitation-focused scenarios, higher alpha with task-appropriate gamma is better

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:93-99](), [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:284-304]()

## Conclusion: Best Practices for Hyperparameter Selection

Based on the analysis, several recommendations emerge for hyperparameter selection in Q-learning:

1. **Start with moderate values**: Alpha ≈ 0.1, Gamma ≈ 0.6 as a reasonable starting point
2. **Adjust based on observation**:
   - If learning is too slow → increase alpha
   - If behavior is unstable → decrease alpha
   - If agent is too short-sighted → increase gamma
   - If agent is overly focused on distant rewards → decrease gamma
3. **Systematic testing**: When possible, conduct a grid search across plausible hyperparameter values
4. **Task-specific tuning**: Consider the nature of the task (short vs. long horizon) when setting gamma

The hyperparameter analysis demonstrates that reinforcement learning algorithms require careful tuning to achieve optimal performance, and that this process is an essential part of agent development.

Sources: [01_taxi/notebooks/03_q_agent_hyperparameters_analysis.ipynb:16-21]()

---

# Page: Mountain Car Environment (SARSA)

# Mountain Car Environment (SARSA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_mountain_car/README.md](02_mountain_car/README.md)
- [02_mountain_car/notebooks/00_environment.ipynb](02_mountain_car/notebooks/00_environment.ipynb)
- [02_mountain_car/notebooks/01_random_agent_baseline.ipynb](02_mountain_car/notebooks/01_random_agent_baseline.ipynb)
- [02_mountain_car/src/base_agent.py](02_mountain_car/src/base_agent.py)
- [02_mountain_car/src/config.py](02_mountain_car/src/config.py)
- [02_mountain_car/src/viz.py](02_mountain_car/src/viz.py)

</details>



This document describes the implementation of the SARSA (State-Action-Reward-State-Action) reinforcement learning algorithm to solve the MountainCar-v0 environment. This is the second environment in the hands-on reinforcement learning course progression, building upon the Q-learning concepts from the Taxi environment while introducing a more complex environment and a new on-policy learning algorithm.

## Environment Overview

The Mountain Car environment presents a challenging reinforcement learning problem where a car must climb a steep hill. The car's engine is not powerful enough to climb the hill directly from a standstill, requiring the agent to learn a policy that builds momentum by moving back and forth.

```mermaid
graph TD
    subgraph "MountainCar-v0 Environment"
        A["Initial Position"] --> B["Car on Hill"]
        B -- "Build Momentum" --> C["Swing Back and Forth"]
        C --> D["Reach Goal Position"]
        
        subgraph "State Space"
            E["Position: -1.2 to 0.6"]
            F["Velocity: -0.07 to 0.07"]
        end
        
        subgraph "Action Space"
            G["0: Accelerate Left"]
            H["1: Do Nothing"]
            I["2: Accelerate Right"]
        end
    end
```

Sources: [02_mountain_car/notebooks/00_environment.ipynb](), [02_mountain_car/src/viz.py:13-50]()

### Environment Characteristics

- **State Space**: Continuous 2D state represented by position (-1.2 to 0.6) and velocity (-0.07 to 0.07)
- **Action Space**: Discrete with 3 possible actions (accelerate left, do nothing, accelerate right)
- **Reward Structure**: -1 for each time step until the goal is reached
- **Goal**: Reach the position 0.5 (top of the hill)
- **Default Episode Limit**: 200 steps (extended to 1000 in the implementation)

## SARSA Algorithm

SARSA is an on-policy reinforcement learning algorithm that learns from actual experiences using the following update rule:

Q(s, a) ← Q(s, a) + α[r + γQ(s', a') - Q(s, a)]

Where:
- Q(s, a) is the value of taking action a in state s
- α is the learning rate
- r is the reward
- γ is the discount factor
- s' is the next state
- a' is the next action chosen according to the current policy

```mermaid
flowchart TD
    A["Observe State s"] --> B["Choose Action a\n(Based on Q-values)"]
    B --> C["Execute Action a"]
    C --> D["Observe Reward r\nand Next State s'"]
    D --> E["Choose Next Action a'\n(Based on Q-values)"]
    E --> F["Update Q-value:\nQ(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    F --> G["s ← s', a ← a'"]
    G --> B
```

Sources: [02_mountain_car/README.md:1-9]()

### Difference from Q-Learning

Unlike Q-learning (used in the Taxi environment), SARSA is an on-policy algorithm that learns from the actions actually taken by the agent rather than assuming optimal future actions. This makes SARSA more conservative in stochastic environments but potentially slower to converge.

## Implementation

The implementation uses a discretized state space to make the continuous MountainCar environment suitable for tabular learning methods.

```mermaid
graph TD
    subgraph "System Components"
        BC["BaseAgent Abstract Class"] --> |"Inherits"| SA["SARSA Agent"]
        BC --> |"Inherits"| RA["Random Agent"]
        
        subgraph "Training & Evaluation"
            TL["Training Loop"]
            EV["Evaluation Function"]
        end
        
        subgraph "Visualization"
            PP["Policy Plotting"]
            VID["Video Rendering"]
        end
        
        SA --> TL
        RA --> EV
        SA --> EV
        SA --> PP
        SA --> VID
    end
```

Sources: [02_mountain_car/src/base_agent.py:1-31](), [02_mountain_car/notebooks/01_random_agent_baseline.ipynb:81-90]()

### Key Components

1. **BaseAgent**: Abstract base class defining the interface for all agents
2. **RandomAgent**: Implementation of an agent that selects actions randomly
3. **SarsaAgent**: Implementation of the SARSA algorithm
4. **Training Loop**: Handles episode execution, learning, and statistics collection
5. **Evaluation Function**: Assesses agent performance across multiple episodes
6. **Visualization Tools**: For policy visualization and agent demonstration

### State Discretization

Since the MountainCar environment has a continuous state space but we're using a tabular method, the state is discretized into bins:

```mermaid
flowchart TD
    A["Continuous State\n(Position, Velocity)"] --> B["Apply Discretization"]
    B --> C["Discretized State\n(Position Bin, Velocity Bin)"]
    C --> D["Index into Q-table"]
```

Sources: [02_mountain_car/notebooks/00_environment.ipynb:15-25]()

## Evaluation and Results

The SARSA agent is evaluated against a random agent baseline to demonstrate learning effectiveness.

### Random Agent Baseline

The random agent performs poorly, typically failing to reach the goal within the episode limit:

| Metric | Value |
|--------|-------|
| Success Rate | 0% |
| Average Reward | -1000 (with 1000 step limit) |
| Maximum Position | Varies, typically below 0.5 |

Sources: [02_mountain_car/notebooks/01_random_agent_baseline.ipynb:98-118]()

### SARSA Agent Performance

The SARSA agent demonstrates the ability to learn an effective policy:

| Metric | Value |
|--------|-------|
| Success Rate | ~90% after training |
| Average Reward | Varies based on training duration |
| Average Steps to Goal | Typically 150-300 |

## Visualization Tools

The repository provides tools for visualizing the agent's performance and learned policy:

1. **Policy Visualization**: Shows which action the agent would take for each state
2. **Video Rendering**: Displays the agent's performance in the environment

These tools help understand how the agent behaves and whether it has learned effective strategies.

Sources: [02_mountain_car/src/viz.py:13-82]()

## Position in the Course Progression

This implementation is part of a progressive learning path in reinforcement learning:

```mermaid
graph LR
    A["01_taxi: Q-Learning\n(Tabular, Discrete Environment)"] --> B["02_mountain_car: SARSA\n(Tabular with Discretization)"]
    B --> C["03_cart_pole: Deep Q-Network\n(Function Approximation)"]
    C --> D["04_lunar_lander: Policy Gradient\n(Policy-Based Learning)"]
```

Sources: [02_mountain_car/README.md:6-8]()

The Mountain Car with SARSA represents an intermediate step in complexity, introducing:

1. A continuous state space that requires discretization
2. The concept of building momentum to achieve goals
3. On-policy learning versus the off-policy Q-learning from the previous environment

For more information about the SARSA agent implementation specifics, see [SARSA Agent Implementation](#3.1).

---

# Page: SARSA Agent Implementation

# SARSA Agent Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_mountain_car/notebooks/02_sarsa_agent.ipynb](02_mountain_car/notebooks/02_sarsa_agent.ipynb)
- [02_mountain_car/src/loops.py](02_mountain_car/src/loops.py)
- [02_mountain_car/src/momentum_agent.py](02_mountain_car/src/momentum_agent.py)
- [02_mountain_car/src/random_agent.py](02_mountain_car/src/random_agent.py)
- [02_mountain_car/src/sarsa_agent.py](02_mountain_car/src/sarsa_agent.py)

</details>



## Purpose and Scope

This document details the implementation of the SARSA (State-Action-Reward-State-Action) algorithm for solving the Mountain Car environment. SARSA is an on-policy reinforcement learning algorithm that uses temporal differences to learn a policy. This page covers the agent's architecture, state discretization approach, action selection strategy, and parameter update mechanism. For more basic reinforcement learning concepts introduced in the Taxi environment, see [Q-Learning Implementation](#2.2).

## SARSA Overview

SARSA is a temporal difference (TD) learning algorithm that differs from Q-learning in its update rule. While Q-learning is an off-policy algorithm that updates based on the maximum next action value, SARSA is an on-policy algorithm that uses the actual next action selected by the policy for its updates.

```mermaid
flowchart TB
    subgraph "SARSA Algorithm Flow"
        A["Initialize Q(s,a)"] --> B["Observe current state s"]
        B --> C["Choose action a using policy derived from Q"]
        C --> D["Take action a, observe r, s'"]
        D --> E["Choose action a' for state s' using policy"]
        E --> F["Update Q(s,a) using s,a,r,s',a'"]
        F --> G["s ← s', a ← a'"]
        G --> |"Loop until terminal state"| D
    end
```

Sources: [02_mountain_car/src/sarsa_agent.py]()

## Agent Implementation

The SARSA agent implementation consists of a class that handles state discretization, action selection, and Q-table updates. The agent is integrated with training and evaluation loops.

```mermaid
classDiagram
    class BaseAgent {
        +get_action()
        +update_parameters()
    }
    
    class SarsaAgent {
        -env
        -q_table
        -alpha
        -gamma
        +__init__(env, alpha, gamma)
        +_init_q_table()
        +_discretize_state(state)
        +get_action(state, epsilon)
        +update_parameters(state, action, reward, next_state, epsilon)
    }
    
    BaseAgent <|-- SarsaAgent
    
    class Loops {
        +train(agent, env, n_episodes, epsilon)
        +evaluate(agent, env, n_episodes, epsilon)
    }
    
    SarsaAgent -- Loops : "uses >"
```

Sources: [02_mountain_car/src/sarsa_agent.py](), [02_mountain_car/src/loops.py]()

### State Discretization

The Mountain Car environment has a continuous state space, which needs to be discretized to create a tabular representation. The SARSA agent discretizes the state space as follows:

```mermaid
flowchart LR
    A["Continuous State Space"] --> B["Discretization Function"]
    B --> C["Discrete State Indices"]
    
    subgraph "State Components"
        D["Position (-1.2 to 0.6)"]
        E["Velocity (-0.07 to 0.07)"]
    end
    
    subgraph "Discretized Grid"
        F["Position: 18 bins"]
        G["Velocity: 14 bins"]
    end
    
    D --> A
    E --> A
    C --> F
    C --> G
```

Sources: [02_mountain_car/src/sarsa_agent.py:32-35]()

The agent transforms continuous state values by:
1. Subtracting the minimum possible value for each dimension
2. Multiplying by scaling factors [10, 100] for position and velocity respectively
3. Rounding to the nearest integer

This creates a grid of state values that serve as indices for the Q-table.

### Q-Table Initialization

The Q-table is a 3-dimensional array with dimensions representing:
1. Discretized position states
2. Discretized velocity states
3. Possible actions (0 = left, 1 = no acceleration, 2 = right)

| Component | Structure | Details |
|-----------|-----------|---------|
| Q-table | 3D numpy array | Dimensions: [position states, velocity states, actions] |
| Initial values | All zeros | Q(s,a) = 0 for all state-action pairs |

Sources: [02_mountain_car/src/sarsa_agent.py:17-30]()

### Action Selection

The agent uses an epsilon-greedy strategy for action selection, balancing exploration and exploitation:

```mermaid
flowchart TD
    A["get_action(state, epsilon)"] --> B{"random < epsilon?"}
    B -->|"Yes (Explore)"| C["Random action"]
    B -->|"No (Exploit)"| D["Discretize state"]
    D --> E["Select action with max Q-value"]
    C --> F["Return action"]
    E --> F
```

Sources: [02_mountain_car/src/sarsa_agent.py:37-47]()

### SARSA Update Rule

The core of the SARSA algorithm is its update rule, which is implemented in the `update_parameters` method:

```mermaid
flowchart LR
    A["Current State (s)"] --> C
    B["Current Action (a)"] --> C
    D["Reward (r)"] --> C
    E["Next State (s')"] --> F["Next Action (a')"]
    F --> C
    
    subgraph "SARSA Update"
        C["Q(s,a) += α * (r + γ * Q(s',a') - Q(s,a))"]
    end
```

Sources: [02_mountain_car/src/sarsa_agent.py:49-60]()

The update rule differs from Q-learning in that SARSA uses the actual next action (`a'`) selected by the policy, rather than the maximum possible action value. This makes SARSA an on-policy algorithm, as it learns values based on the actual behavior of the current policy.

## Training and Evaluation Loops

The SARSA agent interacts with the environment through training and evaluation loops. These loops handle episode management, state transitions, and agent updates.

```mermaid
flowchart TD
    subgraph "Training Loop"
        A["Initialize episode"] --> B["Reset environment"]
        B --> C["Agent selects action"]
        C --> D["Environment returns next_state, reward, done"]
        D --> E["Agent updates parameters"]
        E --> F{"Episode done?"}
        F -->|"No"| C
        F -->|"Yes"| G{"More episodes?"}
        G -->|"Yes"| A
        G -->|"No"| H["Return metrics"]
    end
```

Sources: [02_mountain_car/src/loops.py:6-50]()

### Training Function

The training function:
1. Runs the agent for a specified number of episodes
2. Handles epsilon as either a fixed value or a function of episode number
3. Tracks reward per episode and maximum position reached
4. Updates the agent's parameters after each action

### Evaluation Function

The evaluation function works similarly to the training function but is typically used with a different epsilon value to test how well the agent performs with less exploration.

Sources: [02_mountain_car/src/loops.py:53-92]()

## SARSA vs. Q-Learning Comparison

While both SARSA and Q-Learning are TD learning algorithms, they differ in how they update their value functions:

| Aspect | SARSA | Q-Learning |
|--------|-------|------------|
| Update formula | Q(s,a) += α[r + γQ(s',a') - Q(s,a)] | Q(s,a) += α[r + γ max<sub>a'</sub> Q(s',a') - Q(s,a)] |
| Policy type | On-policy | Off-policy |
| Next action | Uses actual next action (a') | Uses best possible next action |
| Behavior | More conservative in risky environments | More aggressive, learns optimal policy regardless of exploration |
| Code implementation | [02_mountain_car/src/sarsa_agent.py]() | [01_taxi/src/q_learning_agent.py]() (from Taxi environment) |

Sources: [02_mountain_car/src/sarsa_agent.py:49-60]()

## Usage Example

The SARSA agent is instantiated with the environment and hyperparameters (alpha and gamma), then used with the training and evaluation loops:

```
env = gym.make('MountainCar-v0')
alpha = 0.1  # Learning rate
gamma = 0.6  # Discount factor
agent = SarsaAgent(env, alpha, gamma)
rewards, max_positions = train(agent, env, n_episodes=100, epsilon=0.1)
```

Sources: [02_mountain_car/src/loops.py:94-107]()

## Summary

The SARSA agent implementation provides an on-policy temporal difference learning approach to solve the Mountain Car problem. By discretizing the continuous state space, using epsilon-greedy exploration, and updating state-action values with the SARSA update rule, the agent can learn to navigate the Mountain Car environment efficiently.

---

# Page: Cart Pole Environment (Q-Learning)

# Cart Pole Environment (Q-Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/README.md](03_cart_pole/README.md)
- [03_cart_pole/requirements.txt](03_cart_pole/requirements.txt)
- [03_cart_pole/src/q_agent.py](03_cart_pole/src/q_agent.py)
- [03_cart_pole/src/utils.py](03_cart_pole/src/utils.py)

</details>



## Purpose and Scope

This document describes the implementation of Q-Learning for the Cart Pole environment, an environment where function approximation becomes necessary for the first time in our reinforcement learning journey. The Cart Pole environment serves as a transition from basic tabular methods (as seen in [Taxi Environment (Q-Learning)](#2)) to function approximation techniques that will form the foundation of deep reinforcement learning.

This section covers:
- The Cart Pole environment and its characteristics
- Parametric Q-Learning with linear function approximation
- Deep Q-Learning with neural networks
- Hyperparameter optimization for deep Q-learning agents

For implementation details of the neural network foundations, see [Neural Network Foundations](#4.1).

## Cart Pole Environment Overview

The Cart Pole environment is a classic control problem from OpenAI Gym where a pole is attached to a cart moving along a frictionless track. The goal is to balance the pole upright by applying forces to the cart.

```mermaid
graph TD
    subgraph "CartPole-v1 Environment"
        CP["Cart Pole Env"] --> |"state[4]"| A["Agent"]
        A --> |"action ∈ {0,1}"| CP
        CP --> |"reward, done"| A
    end
    
    subgraph "State Vector"
        S1["Cart Position"]
        S2["Cart Velocity"]
        S3["Pole Angle"]
        S4["Pole Angular Velocity"]
    end
    
    subgraph "Action Space"
        A1["0: Push Left"]
        A2["1: Push Right"]
    end
```

Sources: [03_cart_pole/src/utils.py:46-57](), [03_cart_pole/README.md:24-25]()

### Environment Properties

| Property | Value | Description |
|----------|-------|-------------|
| State Space | 4-dimensional continuous | Cart position, cart velocity, pole angle, pole angular velocity |
| Action Space | 2 discrete actions | 0: Push left, 1: Push right |
| Reward | +1 per step | Agent receives a reward of 1 for each timestep the pole remains upright |
| Episode Termination | After 500 steps or when pole falls | Episode ends when pole angle > 15° or cart position > 2.4 |
| Success | Keeping pole upright for 500 steps | Maximum episode length indicates a successfully balanced pole |

Sources: [03_cart_pole/src/utils.py:95-97]()

## Q-Learning with Function Approximation

For the Cart Pole environment, traditional tabular Q-learning becomes impractical due to the continuous state space. This section introduces two methods of function approximation:

```mermaid
graph TD
    subgraph "Function Approximation Methods"
        Q["Q-Learning"]
        LFA["Linear Function Approximation"]
        DQN["Deep Q-Network"]
        
        Q --> LFA
        Q --> DQN
        
        LFA --> |"Parametric Q-Learning"| PQ["QAgent with Linear Model"]
        DQN --> |"Deep Q-Learning"| DQ["QAgent with Neural Network"]
    end
```

Sources: [03_cart_pole/README.md:17-25](), [03_cart_pole/src/q_agent.py:1-10]()

## QAgent Architecture

The core component of both parametric and deep Q-learning implementations is the `QAgent` class, which handles interactions with the environment, learning, and policy execution.

```mermaid
classDiagram
    class QAgent {
        +env: gym.Env
        +q_net: nn.Module
        +target_q_net: nn.Module
        +memory: AgentMemory
        +act(state, epsilon): int
        +observe(state, action, reward, next_state, done): None
        +replay(): None
        +save_to_disk(path): None
        +load_from_disk(env, path): QAgent
    }
    
    class AgentMemory {
        +push(state, action, reward, next_state, done): None
        +sample(batch_size): Batch
    }
    
    QAgent --> AgentMemory: uses
```

Sources: [03_cart_pole/src/q_agent.py:42-353]()

### Key Components

1. **Main Networks**:
   - `q_net`: The primary Q-network that estimates action values
   - `target_q_net`: A separate network with the same architecture as `q_net` but updated less frequently for training stability

2. **Experience Replay**:
   - `memory`: Buffer that stores transitions (state, action, reward, next_state, done) for batch learning
   - Helps break correlations between consecutive samples and improves learning stability

3. **Exploration Strategy**:
   - Epsilon-greedy policy with annealing epsilon
   - Balances exploration and exploitation throughout training

4. **State Preprocessing**:
   - Optional state normalization to improve learning
   - Handles reshaping and device placement for tensor operations

Sources: [03_cart_pole/src/q_agent.py:92-146]()

## Learning Process

The Q-Learning process in the Cart Pole environment follows a specific flow:

```mermaid
sequenceDiagram
    participant Env as CartPole Environment
    participant Agent as QAgent
    participant Memory as Experience Memory
    participant QNet as Q Network
    participant Target as Target Q Network
    
    Env->>Agent: state
    Agent->>QNet: Forward pass(state)
    QNet->>Agent: Q values
    Agent->>Env: action (epsilon-greedy)
    Env->>Agent: next_state, reward, done
    Agent->>Memory: store(state, action, reward, next_state, done)
    
    loop Every freq_steps_train steps
        Agent->>Memory: sample batch
        Memory->>Agent: experiences
        Agent->>QNet: update parameters
        
        opt Every freq_steps_update_target steps
            Agent->>Target: copy parameters from QNet
        end
    end
```

Sources: [03_cart_pole/src/q_agent.py:215-313]()

### Learning Algorithm

The core learning algorithm implemented in the `replay()` method uses the following steps:

1. Sample a batch of experiences from memory
2. Compute current Q-values for the sampled states
3. Compute target Q-values using the target network and TD learning
4. Calculate MSE loss between current and target Q-values
5. Update the Q-network parameters through backpropagation

The TD target formula used is:
```
target_q_values = (1 - done_batch) * next_q_values * discount_factor + reward_batch
```

Sources: [03_cart_pole/src/q_agent.py:256-313]()

## Parametric Q-Learning

Parametric Q-Learning uses a linear model to approximate the Q-function.

### Linear Model Implementation

The linear model maps the 4-dimensional state to 2 Q-values (one for each action) using a simple linear transformation. This is the simplest form of function approximation but can be effective for the Cart Pole problem.

```mermaid
graph LR
    subgraph "Linear Q-Agent"
        I["Input Layer (4)"] --> L["Linear Layer"]
        L --> O["Output Layer (2)"]
    end
```

Sources: [03_cart_pole/README.md:84-89](), [03_cart_pole/src/q_agent.py:169-186]()

## Deep Q-Learning

Deep Q-Learning extends parametric Q-Learning by using a neural network to approximate the Q-function.

### Neural Network Implementation

The neural network architecture is flexible, allowing for different numbers and sizes of hidden layers specified through hyperparameters.

```mermaid
graph LR
    subgraph "Deep Q-Network Architecture"
        I["Input Layer (4)"] --> H1["Hidden Layer 1"]
        H1 --> H2["Hidden Layer 2"]
        H2 --> O["Output Layer (2)"]
    end
```

Sources: [03_cart_pole/README.md:91-95](), [03_cart_pole/src/q_agent.py:166-186]()

### Deep Q-Learning Enhancements

The deep Q-learning implementation includes several enhancements for stability:

1. **Experience Replay Buffer**:
   - Stores transitions to break temporal correlations
   - Samples random batches for training

2. **Target Network**:
   - Separate network with identical architecture but updated less frequently
   - Provides stable targets for Q-learning updates

3. **Gradient Clipping**:
   - Prevents large parameter updates that could destabilize learning
   - Controlled by `max_grad_norm` hyperparameter

4. **Warm-up Period**:
   - Training starts only after collecting sufficient experiences
   - Ensures diverse samples for initial batches

Sources: [03_cart_pole/src/q_agent.py:92-146](), [03_cart_pole/src/q_agent.py:256-313]()

## Hyperparameter System

The Cart Pole implementation includes a sophisticated hyperparameter system that allows for customization of various aspects of the learning process.

```mermaid
graph TD
    subgraph "Hyperparameter Categories"
        HP["Hyperparameters"]
        
        HP --> |"Learning"| LHP["Learning Hyperparameters"]
        HP --> |"Exploration"| EHP["Exploration Hyperparameters"]
        HP --> |"Memory"| MHP["Memory Hyperparameters"]
        HP --> |"Network"| NHP["Network Hyperparameters"]
        
        LHP --> LR["learning_rate"]
        LHP --> DF["discount_factor"]
        LHP --> MG["max_grad_norm"]
        
        EHP --> ES["epsilon_start"]
        EHP --> EE["epsilon_end"]
        EHP --> ED["steps_epsilon_decay"]
        
        MHP --> BS["batch_size"]
        MHP --> MS["memory_size"]
        MHP --> WU["n_steps_warm_up_memory"]
        
        NHP --> HL["nn_hidden_layers"]
        NHP --> FTU["freq_steps_update_target"]
        NHP --> FT["freq_steps_train"]
    end
```

Sources: [03_cart_pole/src/q_agent.py:149-164](), [03_cart_pole/src/q_agent.py:356-389]()

### Key Hyperparameters

| Category | Hyperparameter | Purpose |
|----------|----------------|---------|
| Learning | `learning_rate` | Controls the step size in parameter updates |
| Learning | `discount_factor` | Determines the importance of future rewards |
| Learning | `max_grad_norm` | Limits gradient magnitude to prevent instability |
| Exploration | `epsilon_start` | Initial exploration rate for epsilon-greedy policy |
| Exploration | `epsilon_end` | Final exploration rate after annealing |
| Exploration | `steps_epsilon_decay` | Number of steps over which to anneal epsilon |
| Memory | `batch_size` | Number of experiences used in each training step |
| Memory | `memory_size` | Maximum number of experiences stored in replay buffer |
| Memory | `n_steps_warm_up_memory` | Experiences to collect before starting training |
| Network | `nn_hidden_layers` | Sizes of hidden layers in the neural network |
| Network | `freq_steps_update_target` | Frequency of target network updates |
| Network | `freq_steps_train` | Frequency of training updates |

Sources: [03_cart_pole/src/q_agent.py:65-90](), [03_cart_pole/src/q_agent.py:149-164]()

## Training System

The training system orchestrates the agent's learning process and evaluation.

```mermaid
graph LR
    subgraph "Training System"
        T["train()"] --> A["QAgent"]
        A --> |"act()"| CP["CartPole-v1"]
        CP --> |"step()"| A
        A --> |"observe()"| M["AgentMemory"]
        A --> |"replay()"| U["Model Updates"]
        T --> |"Logging"| TB["TensorBoard"]
    end
```

Sources: [03_cart_pole/src/q_agent.py:435-447]()

### Training and Evaluation

The training process includes:

1. **Environment Interaction**:
   - Agent observes state, selects action using epsilon-greedy policy
   - Environment transitions to new state, provides reward

2. **Learning Updates**:
   - Agent stores experiences in memory
   - Periodically samples batches for Q-network updates
   - Updates target network at specified intervals

3. **Evaluation**:
   - Periodically evaluates policy performance
   - Tracks success rate (percentage of episodes reaching max steps)

4. **Monitoring**:
   - TensorBoard integration for tracking loss, rewards, and other metrics
   - Model saving and checkpointing

Sources: [03_cart_pole/src/q_agent.py:311-313](), [03_cart_pole/src/q_agent.py:435-447]()

## Agent Persistence

The system includes mechanisms for saving and loading agents, allowing for:

1. **Model Persistence**:
   - Saves Q-network parameters to disk
   - Stores hyperparameters in JSON format
   - Maintains state normalization statistics

2. **Agent Recovery**:
   - Loads saved models and hyperparameters
   - Reconstructs agent state for evaluation or further training

Sources: [03_cart_pole/src/q_agent.py:314-353]()

## Integration with Other Systems

```mermaid
graph TD
    subgraph "System Integration"
        CP["CartPole-v1"] --> QA["QAgent"]
        QA --> TB["TensorBoard Logging"]
        QA --> MP["Model Persistence"]
        QA --> HPO["Hyperparameter Optimization"]
        
        TB --> VIZ["Visualization"]
        HPO --> OPT["Optuna"]
        OPT --> MLB["MLflow Tracking"]
    end
```

Sources: [03_cart_pole/README.md:97-99]()

The Cart Pole Q-Learning implementation is designed to integrate with:

1. **TensorBoard** for experiment tracking and visualization
2. **Hyperparameter optimization** systems (covered in detail in [Hyperparameter Optimization](#4.4))
3. **Google Colab** for cloud-based training (covered in [Google Colab Integration](#4.5))

This modular approach allows for flexible experimentation and scaling of reinforcement learning models for the Cart Pole environment.

---

# Page: Neural Network Foundations

# Neural Network Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/images/neural_net_homework.jpg](03_cart_pole/images/neural_net_homework.jpg)
- [03_cart_pole/images/nn_3_hidden_layers_sml.jpg](03_cart_pole/images/nn_3_hidden_layers_sml.jpg)
- [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb](03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb)
- [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb](03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb)
- [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb](03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb)
- [03_cart_pole/notebooks/08_homework.ipynb](03_cart_pole/notebooks/08_homework.ipynb)

</details>



This document explains the fundamental concepts of neural networks as they apply to reinforcement learning, particularly for function approximation in Q-learning algorithms. Neural networks serve as a critical bridge between the simpler tabular methods covered earlier in the course and the more complex Deep Q-Learning approaches that follow in [section 4.3](#4.3).

## Purpose and Scope

This page covers:
- Basic neural network concepts and architecture
- Multi-Layer Perceptrons (MLPs) and their components
- Forward propagation and activation functions
- How neural networks approximate Q-functions
- Implementation details specific to the hands-on-RL repository

## Neural Networks for Function Approximation

In reinforcement learning, we often need to estimate value functions or policies for large or continuous state spaces. When state spaces grow too large, tabular methods (storing values for each state-action pair) become impractical. Neural networks solve this problem by learning to approximate these functions.

### Key Benefits of Neural Networks in RL

- Handle continuous state spaces efficiently
- Generalize across similar states
- Extract relevant features automatically
- Scale to high-dimensional problems

Sources: [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb:1-19]()

## Multi-Layer Perceptron Architecture

The neural networks used in this repository are Multi-Layer Perceptrons (MLPs), which are the most basic form of deep neural networks.

### MLP Structure Diagram

```mermaid
flowchart LR
    subgraph "MLP Q-Network Architecture"
        I[/"Input Layer\n(State Features)"/] --> H1["Hidden Layer 1\n(256 neurons)"]
        H1 --> H2["Hidden Layer 2\n(256 neurons)"]
        H2 --> O[/"Output Layer\n(Q-values for actions)"/]
    end

    subgraph "Neuron Detail"
        direction TB
        i1((x1)) --> |w1| n1
        i2((x2)) --> |w2| n1[(Σ + b)]
        i3((x3)) --> |w3| n1
        n1 --> |"f(x)"| out((Output))
    end
```

An MLP consists of:
- **Input layer**: Takes state features (like cart position, velocity)
- **Hidden layers**: Process inputs through weighted connections
- **Output layer**: Produces Q-values for each possible action
- **Weights and biases**: Parameters adjusted during training

The default architecture in our implementation uses two hidden layers with 256 neurons each, resulting in approximately 67,586 trainable parameters.

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:11-26](), [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb:8-18]()

## Forward Propagation Process

Forward propagation is the process of passing input data through the network to generate outputs. In Q-learning, this means converting state information into Q-values.

### Forward Propagation Diagram

```mermaid
flowchart LR
    subgraph "Forward Propagation"
        I["State Vector\n[position, velocity,\nangle, angular_velocity]"] --> M1["Matrix Multiply\n(Weights 1)"]
        M1 --> A1["Add Bias 1"]
        A1 --> AF1["Apply ReLU\nActivation"]
        AF1 --> M2["Matrix Multiply\n(Weights 2)"]
        M2 --> A2["Add Bias 2"]
        A2 --> AF2["Apply ReLU\nActivation"]
        AF2 --> M3["Matrix Multiply\n(Weights 3)"]
        M3 --> A3["Add Bias 3"]
        A3 --> O["Q-values\n[Q(s,a=0), Q(s,a=1)]"]
    end
```

The mathematical operations for each layer:
1. **Linear transformation**: z = Wx + b
   - W: weight matrix
   - x: input vector
   - b: bias vector
2. **Activation function**: a = f(z)
   - Typically ReLU: f(z) = max(0, z)

For CartPole:
- Input: 4 state features (cart position, cart velocity, pole angle, pole velocity)
- Output: 2 Q-values (one for each possible action)

Sources: [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb:15-18](), [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:132-153]()

## Neural Network for Q-Learning

In Deep Q-Learning, the neural network approximates the Q-function, which maps state-action pairs to expected future rewards.

### Q-Network Relationship Diagram

```mermaid
flowchart TB
    subgraph "Q-Learning with Neural Networks"
        S["State"] --> NN["Neural Network\n(Q-Network)"]
        NN --> QV["Q-Values"]
        QV --> |"argmax"| A["Selected Action"]
        
        subgraph "Training Process"
            E["Experience\n(s, a, r, s')"] --> L["Loss Calculation\nMSE(Q(s,a), r + γ·max Q(s',a'))"]
            L --> BP["Backpropagation"]
            BP --> UP["Update Parameters"]
        end
    end
```

The neural network replaces the Q-table from tabular Q-learning:
- In **tabular Q-learning**: Look up Q(s,a) in a table
- In **Deep Q-learning**: Calculate Q(s,a) using neural network forward pass

This approach enables:
- Handling continuous state spaces
- Generalization to unseen states
- Memory-efficient representation of the Q-function

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:127-153](), [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb:10-18]()

## Network Implementation Details

The QAgent class implements a Deep Q-Network with the following components:

### QAgent Architecture Diagram

```mermaid
classDiagram
    class QAgent {
        policy_net: Neural Network
        target_net: Neural Network
        optimizer: Adam
        memory: ReplayBuffer
        epsilon: float
        select_action(state)
        update_model()
        store_transition(s, a, r, s')
    }
    
    QAgent --> "ReplayBuffer" : stores experiences
    QAgent --> "Policy Network" : predicts Q-values
    QAgent --> "Target Network" : stabilizes training
    QAgent --> "Optimizer" : updates weights
    
    class ReplayBuffer {
        capacity: int
        push(experience)
        sample(batch_size)
    }
    
    class "Neural Network" {
        hidden_layers: List[int]
        forward(x)
    }
```

Key implementation features:
- **Two networks**: Policy network (updated frequently) and target network (updated periodically)
- **Experience replay**: Stores and randomly samples transitions for training
- **Epsilon-greedy policy**: Balances exploration and exploitation
- **Gradient clipping**: Prevents extreme parameter updates

The QAgent has approximately 67,586 parameters when using the default architecture of [256, 256] hidden layer neurons.

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:84-153](), [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb:128-131]()

## Hyperparameters and Their Impact

Hyperparameter selection significantly affects training performance and stability.

### Key Hyperparameters Table

| Hyperparameter | Good Value | Bad Value | Purpose |
|----------------|------------|-----------|---------|
| learning_rate | 0.00045 | 0.00017 | Controls step size during optimization |
| discount_factor | 0.99 | 0.95 | Weights future rewards |
| batch_size | 16 | 32 | Number of samples per gradient update |
| memory_size | 100000 | 10000 | Capacity of experience replay buffer |
| freq_steps_train | 8 | 8 | Training frequency (every N steps) |
| freq_steps_update_target | 10 | 10 | Target network update frequency |
| n_gradient_steps | 16 | 4 | Number of gradient steps per update |
| nn_hidden_layers | [256, 256] | [256, 256] | Neural network architecture |
| epsilon_end | 0.063 | 0.198 | Final exploration rate |
| steps_epsilon_decay | 10000 | 1000 | How quickly exploration decreases |

### Performance Comparison

With good hyperparameters, the agent achieves perfect performance (average reward: 500.00), while with bad hyperparameters, performance is significantly degraded (average reward: 177.89).

The key differences between good and bad configurations:
- Higher learning rate in good configuration
- Higher discount factor in good configuration (more future-focused)
- More gradient steps per update (16 vs 4)
- Slower epsilon decay (10000 vs 1000 steps)
- Lower final epsilon (0.063 vs 0.198)

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:84-106](), [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb:82-101]()

## Training Process Overview

The training process involves several interconnected steps:

```mermaid
flowchart TB
    I["Initialize\nQAgent"] --> T["Training Loop"]
    
    subgraph "Training Loop"
        S["Observe State"] --> A["Select Action\n(ε-greedy)"]
        A --> E["Execute Action\nin Environment"]
        E --> R["Receive Reward\nand Next State"]
        R --> M["Store in\nReplay Memory"]
        M --> C{"Memory\nFull Enough?"}
        C -->|"Yes"| U["Update Network\n- Sample batch\n- Compute loss\n- Backpropagate\n- Update weights"]
        C -->|"No"| S
        U --> TU{"Time to Update\nTarget Network?"}
        TU -->|"Yes"| UT["Update Target\nNetwork Parameters"]
        TU -->|"No"| S
        UT --> S
    end
    
    T --> EV["Evaluate Agent\n- Run greedy policy\n- Compute average reward"]
```

This cyclical process of gathering experience, storing it, and updating the neural network is at the core of Deep Q-Learning.

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:223-248](), [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb:223-248]()

## Summary

Neural networks provide a powerful function approximation method for reinforcement learning, enabling agents to handle complex state spaces. The Multi-Layer Perceptron architecture used in this repository effectively learns to map states to Q-values, with performance highly dependent on hyperparameter selection.

Understanding these neural network foundations is essential before moving on to the implementation details of parametric Q-learning and Deep Q-Learning covered in subsequent sections.

---

# Page: Parametric Q-Learning

# Parametric Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/notebooks/00_environment.ipynb](03_cart_pole/notebooks/00_environment.ipynb)
- [03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb](03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb)
- [03_cart_pole/src/q_agent.py](03_cart_pole/src/q_agent.py)
- [03_cart_pole/src/supervised_ml.py](03_cart_pole/src/supervised_ml.py)
- [03_cart_pole/src/utils.py](03_cart_pole/src/utils.py)

</details>



Parametric Q-Learning extends traditional Q-Learning by using function approximation instead of a discrete state-action value table. This approach is essential for tackling environments with continuous or high-dimensional state spaces like the Cart Pole problem. For tabular Q-Learning implementations, see [Q-Learning Implementation](#2.2).

## Purpose and Overview

This document explains how Parametric Q-Learning is implemented in the Cart Pole environment, where a linear function approximator is used to estimate Q-values. We'll cover:

- The architecture and components of the Q-agent
- The function approximation approach
- The training process
- Key hyperparameters and their significance
- Implementation details

## Parametric Q-Learning Architecture

```mermaid
graph TD
    subgraph "QAgent Components"
        Q_Net["q_net: Main Q-Network"]
        Target_Q_Net["target_q_net: Target Network"]
        Memory["memory: Experience Buffer"]
        Act["act(): Action Selection (ε-greedy)"]
        Replay["replay(): Parameter Updates"]
        Observe["observe(): Experience Collection"]
        
        Q_Net --> Act
        Act -->|"select action"| Env
        Env -->|"state, reward"| Observe
        Observe --> Memory
        Memory -->|"sample batch"| Replay
        Replay -->|"update weights"| Q_Net
        Q_Net -.->|"copy parameters\nperiodically"| Target_Q_Net
    end
    
    subgraph "Environment"
        Env["CartPole-v1"]
    end
```

Sources: [03_cart_pole/src/q_agent.py:42-353]()

## Function Approximation vs. Q-Tables

In tabular Q-Learning, we use a table to store Q-values for every state-action pair. This becomes impractical for continuous state spaces like Cart Pole, where the state includes cart position, velocity, pole angle, and angular velocity.

Parametric Q-Learning solves this problem by using a parameterized function (like a linear model or neural network) to approximate the Q-function:

```mermaid
graph LR
    subgraph "Input State"
        S["State Vector (4 dimensions):
        - Cart Position
        - Cart Velocity
        - Pole Angle
        - Angular Velocity"]
    end
    
    subgraph "Function Approximator"
        LinModel["Linear Model or Neural Network
        (weights θ)"]
    end
    
    subgraph "Output"
        Q["Q-values for actions:
        - Push Left (0)
        - Push Right (1)"]
    end
    
    S --> LinModel
    LinModel --> Q
```

Sources: [03_cart_pole/src/q_agent.py:166-187](), [03_cart_pole/src/utils.py:46-57]()

## Implementation Details

The `QAgent` class implements Parametric Q-Learning with these key components:

1. **Neural Networks**:
   - `q_net`: The main network that approximates the Q-function
   - `target_q_net`: A copy of the main network, updated less frequently for stability

2. **Experience Memory**:
   - `memory`: Stores past state transitions for experience replay

3. **Key Methods**:
   - `act()`: Selects actions using epsilon-greedy policy
   - `observe()`: Records experiences
   - `replay()`: Updates model parameters using batches of experiences

```mermaid
sequenceDiagram
    participant Agent as QAgent
    participant Env as Environment
    participant Memory as ReplayBuffer
    participant QNet as q_net
    participant TargetNet as target_q_net
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    loop For each step in episode
        Agent->>QNet: Forward state
        QNet->>Agent: Q-values
        Agent->>Agent: Apply epsilon-greedy
        Agent->>Env: Take action
        Env->>Agent: Next state, reward, done
        Agent->>Memory: Store (s,a,r,s',done)
        
        opt Every freq_steps_train steps
            Agent->>Memory: Sample batch
            Memory->>Agent: Experiences
            Agent->>TargetNet: Get target Q-values
            Agent->>QNet: Update parameters
        end
        
        opt Every freq_steps_update_target steps
            Agent->>TargetNet: Copy weights from q_net
        end
    end
```

Sources: [03_cart_pole/src/q_agent.py:215-243](), [03_cart_pole/src/q_agent.py:245-254](), [03_cart_pole/src/q_agent.py:256-313]()

## Parameter Updates

The core of learning happens in the `replay()` method:

1. Sample a batch of experiences (s, a, r, s', done) from memory
2. Compute target Q-values using the target network and reward signal
3. Update the main network to minimize the difference between predicted and target Q-values

The update rule follows the standard Q-learning approach:

Target Q-value = reward + discount_factor * max(Q'(s', a'))  # for non-terminal states

Sources: [03_cart_pole/src/q_agent.py:256-313]()

## Hyperparameters

The performance of the algorithm depends on several key hyperparameters:

| Hyperparameter | Typical Value | Purpose |
|----------------|---------------|---------|
| learning_rate | 0.0005652 | Controls step size in network updates |
| discount_factor | 0.99 | Weight of future rewards |
| batch_size | 64 | Number of experiences sampled for each update |
| memory_size | 100000 | Capacity of replay buffer |
| freq_steps_train | 128 | How often to update network parameters |
| freq_steps_update_target | 100 | How often to sync target network |
| n_steps_warm_up_memory | 1000 | Experiences to collect before training |
| epsilon_start | 0.9 | Initial exploration rate |
| epsilon_end | 0.043 | Final exploration rate |
| steps_epsilon_decay | 1000 | Steps over which to decay exploration |

Sources: [03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb:77-93]()

## Linear Model for Cart Pole

The simplest form of Parametric Q-Learning uses a linear function approximator. For Cart Pole with 4 state dimensions and 2 actions, the linear model has:

- Input: 4 state variables
- Output: 2 Q-values (one per action)
- Parameters: 10 total (4 weights × 2 actions + 2 biases)

```mermaid
graph LR
    subgraph "State Input"
        X1["Cart Position"]
        X2["Cart Velocity"]
        X3["Pole Angle"]
        X4["Angular Velocity"]
    end
    
    subgraph "Linear Model Parameters"
        W["Weights (8)"]
        B["Biases (2)"]
    end
    
    subgraph "Q-Values Output"
        Q0["Q(s,0): Move Left"]
        Q1["Q(s,1): Move Right"]
    end
    
    X1 & X2 & X3 & X4 --> W
    W --> B
    B --> Q0 & Q1
```

Sources: [03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb:136-139]()

## Training Process

The agent is trained through these steps:

1. Initialize Q-networks and replay memory
2. For each episode:
   - Reset environment and get initial state
   - For each step:
     - Select action using epsilon-greedy policy
     - Execute action, observe reward and next state
     - Store experience in replay memory
     - Periodically sample batch from memory and update Q-network
     - Periodically update target network

Sources: [03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb:534-537](), [03_cart_pole/src/q_agent.py:437-446]()

## Evaluation Results

With optimized hyperparameters, a linear model trained with Parametric Q-Learning can achieve an average reward of ~165 over 1000 evaluation episodes, showing that even a simple linear approximator can effectively solve the Cart Pole environment.

Sources: [03_cart_pole/notebooks/03_linear_q_agent_good_hyperparameters.ipynb:576-589]()

## Practical Benefits

Parametric Q-Learning offers several advantages:
- Handles continuous state spaces
- Requires significantly less memory than tabular approaches
- Can generalize to unseen states through function approximation
- Serves as a foundation for more complex algorithms like Deep Q-Networks (see [Deep Q-Learning](#4.3))

Sources: [03_cart_pole/src/q_agent.py:1-10]()

---

# Page: Deep Q-Learning

# Deep Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/images/neural_net_homework.jpg](03_cart_pole/images/neural_net_homework.jpg)
- [03_cart_pole/images/nn_3_hidden_layers_sml.jpg](03_cart_pole/images/nn_3_hidden_layers_sml.jpg)
- [03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb](03_cart_pole/notebooks/05_crash_course_on_neural_nets.ipynb)
- [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb](03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb)
- [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb](03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb)
- [03_cart_pole/notebooks/08_homework.ipynb](03_cart_pole/notebooks/08_homework.ipynb)
- [03_cart_pole/src/q_agent.py](03_cart_pole/src/q_agent.py)
- [03_cart_pole/src/utils.py](03_cart_pole/src/utils.py)

</details>



This document explains the implementation of Deep Q-Learning in the Cart Pole environment. It covers how neural networks are used to approximate the Q-function, the architecture of the agent, and the key techniques that make Deep Q-Learning effective, such as experience replay and target networks. For information about parametric Q-Learning with linear function approximation, see [Parametric Q-Learning](#4.2).

## 1. Deep Q-Learning Overview

Deep Q-Learning extends traditional Q-Learning by replacing the Q-table with a neural network to approximate the Q-function. This allows the agent to generalize across continuous state spaces and learn effective policies in more complex environments like the Cart Pole problem.

Our implementation progresses through several stages, as noted in the code comments:
1. Linear model trained one sample at a time
2. Linear model trained with batches of data
3. Neural network trained with batches
4. Neural network with memory buffer to reduce sample autocorrelation
5. Neural network with memory buffer and target network for stability (Double Q-Learning)

Sources: [03_cart_pole/src/q_agent.py:1-10]()

## 2. Agent Architecture

The Deep Q-Learning agent architecture integrates several components to effectively learn optimal policies:

```mermaid
flowchart TD
    subgraph "QAgent Architecture"
        E["Environment<br>(CartPole)"] --> |"state"| A["Agent (QAgent)"]
        A --> |"action"| E
        E --> |"reward,<br>next_state,<br>done"| A
        
        subgraph "Neural Networks"
            QNet["Q Network<br>(q_net)"] --- TargetNet["Target Q Network<br>(target_q_net)"]
            TargetNet --> |"copy params<br>periodically"| TargetNet
        end
        
        M["Memory Buffer<br>(AgentMemory)"]
        
        A --> |"observe()"| M
        A --> |"act()"| QNet
        M --> |"sample batch"| A
        A --> |"train"| QNet
    end
```

The agent consists of:

1. **Q-Network**: Main neural network that approximates the Q-function
2. **Target Q-Network**: Separate network with parameters periodically copied from the main network for stable training
3. **Replay Memory**: Buffer storing experience tuples (state, action, reward, next_state, done)
4. **Action Selection Policy**: Epsilon-greedy strategy for balancing exploration and exploitation

Sources: [03_cart_pole/src/q_agent.py:42-352]()

## 3. Implementation Details

### 3.1 Neural Network Models

The Q-function is approximated using a multi-layer perceptron (MLP) neural network that takes state observations as input and outputs Q-values for each possible action.

```mermaid
flowchart LR
    Input["Input Layer<br>(State: 4 dims)"] --> Hidden1["Hidden Layer 1<br>(256 units)"]
    Hidden1 --> Hidden2["Hidden Layer 2<br>(256 units)"]
    Hidden2 --> Output["Output Layer<br>(Actions: 2 dims)"]
    
    style Input fill:white,stroke:black
    style Hidden1 fill:white,stroke:black
    style Hidden2 fill:white,stroke:black
    style Output fill:white,stroke:black
```

The network is initialized in the `_init_models` method, with the architecture specified by the `nn_hidden_layers` parameter:

Sources: [03_cart_pole/src/q_agent.py:166-186](), [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:88-105]()

### 3.2 Experience Replay

Experience replay is implemented through the `AgentMemory` class which stores transitions (state, action, reward, next_state, done) and allows random sampling of batches:

1. New experiences are stored in memory with `observe()` method
2. During training, random batches are sampled to break correlations between consecutive samples
3. The agent initially collects experiences without training (warm-up phase)

Sources: [03_cart_pole/src/q_agent.py:244-254](), [03_cart_pole/src/q_agent.py:276-283]()

### 3.3 Target Network

The target network is a copy of the main Q-network that is updated less frequently, which helps stabilize training:

1. Parameters are periodically copied from the main network to the target network
2. TD targets are computed using the target network's predictions
3. This separation prevents the "moving target" problem in Q-learning

Sources: [03_cart_pole/src/q_agent.py:188-193](), [03_cart_pole/src/q_agent.py:267-270]()

### 3.4 Training Process

The training process occurs in the `replay()` method:

```mermaid
flowchart TD
    Start["Start Training Step"] --> CheckFreq["Check if it's time<br>to train (freq_steps_train)"]
    CheckFreq --> |"No"| End["End"]
    CheckFreq --> |"Yes"| CheckMemory["Check if memory<br>is sufficiently filled"]
    CheckMemory --> |"No"| End
    CheckMemory --> |"Yes"| CheckTarget["Check if it's time to<br>update target network"]
    CheckTarget --> |"Yes"| UpdateTarget["Copy params from<br>q_net to target_q_net"]
    CheckTarget --> |"No"| Gradient["Start gradient updates"]
    UpdateTarget --> Gradient
    Gradient --> SampleBatch["Sample batch from memory"]
    SampleBatch --> ComputeQ["Compute Q-values<br>from main network"]
    ComputeQ --> ComputeTarget["Compute target Q-values<br>from target network"]
    ComputeTarget --> ComputeLoss["Compute MSE loss"]
    ComputeLoss --> UpdateNetwork["Update network params<br>with gradient descent"]
    UpdateNetwork --> CheckGrad["More gradient<br>steps needed?"]
    CheckGrad --> |"Yes"| SampleBatch
    CheckGrad --> |"No"| End
```

Key aspects:
1. Training only happens every `freq_steps_train` steps
2. Wait for `n_steps_warm_up_memory` before starting training
3. Target network updates every `freq_steps_update_target` steps
4. Multiple gradient steps per training iteration (`n_gradient_steps`)
5. MSE loss between current Q-values and TD targets
6. Gradient clipping to avoid exploding gradients

Sources: [03_cart_pole/src/q_agent.py:256-312]()

### 3.5 Action Selection

The `act()` method implements an epsilon-greedy policy:

1. With probability ε: select a random action (exploration)
2. With probability 1-ε: select action with highest Q-value (exploitation)
3. Epsilon decays from `epsilon_start` to `epsilon_end` over `steps_epsilon_decay` steps

Sources: [03_cart_pole/src/q_agent.py:215-243](), [03_cart_pole/src/utils.py:60-73]()

## 4. Key Classes and Methods

### 4.1 QAgent Class

The `QAgent` class encapsulates all the functionality needed for Deep Q-Learning:

```mermaid
classDiagram
    class QAgent {
        -q_net: Neural Network
        -target_q_net: Neural Network
        -memory: AgentMemory
        -optimizer: Adam
        +__init__(env, learning_rate, etc.)
        +act(state, epsilon): action
        +observe(state, action, reward, next_state, done)
        +replay()
        -_preprocess_state(state)
        -_init_models(nn_hidden_layers)
        -_copy_params_to_target_q_net()
        +save_to_disk(path)
        +load_from_disk(env, path)
    }
```

Key methods include:
- `__init__`: Sets up networks, memory, and hyperparameters
- `act`: Selects actions using epsilon-greedy policy
- `observe`: Stores transitions in replay memory
- `replay`: Performs training updates

Sources: [03_cart_pole/src/q_agent.py:42-352]()

### 4.2 Hyperparameters

The agent has numerous hyperparameters that significantly impact performance:

| Hyperparameter | Description | Impact |
|----------------|-------------|--------|
| `learning_rate` | Step size for optimizer | Controls stability and speed of learning |
| `discount_factor` | Weight of future rewards | Higher values prioritize long-term rewards |
| `batch_size` | Number of samples per update | Larger batches provide more stable gradients |
| `memory_size` | Capacity of replay buffer | Determines how many experiences can be stored |
| `freq_steps_update_target` | Frequency of target net updates | Controls stability of learning targets |
| `n_steps_warm_up_memory` | Initial collection before training | Ensures diverse samples for training |
| `nn_hidden_layers` | Network architecture | Affects capacity and generalization |
| `epsilon_start/end/decay` | Exploration parameters | Controls exploration-exploitation balance |

The importance of proper hyperparameter selection is demonstrated in the notebooks showing good vs bad parameters:

Sources: [03_cart_pole/src/q_agent.py:63-164](), [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb:83-98](), [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:88-105]()

## 5. Training and Performance

### 5.1 Training Process

The agent is trained through repeated interactions with the environment:

1. Initialize agent with hyperparameters
2. For each episode:
   - Reset environment
   - For each step:
     - Select action using epsilon-greedy
     - Take action and observe result
     - Store transition in memory
     - Perform training (replay)
3. Periodically evaluate agent performance

Sources: [03_cart_pole/src/q_agent.py:437-444](), [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:247-248]()

### 5.2 Performance Comparison

The performance difference between good and bad hyperparameters is significant:

| Configuration | Average Reward | Solution Rate |
|---------------|----------------|--------------|
| Bad Hyperparameters | ~177.89 | Poor (does not solve) |
| Good Hyperparameters | 500.00 | Perfect (solves consistently) |

The "good" hyperparameters enable the agent to reach maximum possible reward (500) consistently, while "bad" hyperparameters result in suboptimal performance.

Sources: [03_cart_pole/notebooks/06_deep_q_agent_bad_hyperparameters.ipynb:266-277](), [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:289-300]()

## 6. Usage Example

To create and train a Deep Q-Learning agent:

1. Create the CartPole environment
2. Configure hyperparameters
3. Initialize the QAgent
4. Train the agent
5. Evaluate performance

The specific configuration that successfully solves the CartPole environment uses:
- Neural network with two hidden layers (256 units each)
- Learning rate: ~0.00045
- Replay memory size: 100,000
- Target network update frequency: 10 steps
- Appropriate epsilon decay schedule

Sources: [03_cart_pole/notebooks/07_deep_q_agent_good_hyperparameters.ipynb:40-248]()

## Summary

Deep Q-Learning provides a powerful approach for solving control problems with continuous state spaces like the Cart Pole environment. The implementation in this codebase incorporates key advancements in Deep RL:

1. Neural network function approximation
2. Experience replay for sample efficiency and stability
3. Target networks for training stability
4. Epsilon-greedy exploration

With properly tuned hyperparameters, the agent can consistently achieve optimal performance (solving the Cart Pole task). The modular implementation allows for easy experimentation with different architectures and hyperparameters.

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/mlflow_runs/readme.md](03_cart_pole/mlflow_runs/readme.md)
- [03_cart_pole/notebooks/09_hyperparameter_search.ipynb](03_cart_pole/notebooks/09_hyperparameter_search.ipynb)
- [03_cart_pole/notebooks/10_homework.ipynb](03_cart_pole/notebooks/10_homework.ipynb)
- [03_cart_pole/src/config.py](03_cart_pole/src/config.py)
- [03_cart_pole/src/optimize_hyperparameters.py](03_cart_pole/src/optimize_hyperparameters.py)

</details>



This document describes the hyperparameter optimization system implemented for the Cart Pole environment with Deep Q-Learning. Deep Reinforcement Learning algorithms are highly sensitive to hyperparameters, and finding the optimal configuration is crucial for successful training. The system uses Optuna for efficient Bayesian optimization search and MLflow for experiment tracking.

## System Overview

The hyperparameter optimization system automates the process of finding the best configuration for the QAgent. It uses Bayesian search methods to efficiently explore the hyperparameter space, which is much more effective than brute-force approaches like grid search, especially when the hyperparameter space is large.

```mermaid
graph TD
    subgraph "Hyperparameter Optimization System"
        OptunaStudy["optuna.create_study()"] -->|"creates trials"| Trial["optuna.trial.Trial"]
        Trial -->|"passes to"| ObjectiveFunc["objective() function"]
        ObjectiveFunc -->|"samples parameters"| SampleFunc["sample_hyper_parameters()"]
        SampleFunc -->|"returns config"| ObjectiveFunc
        ObjectiveFunc -->|"instantiates"| QAgent["QAgent class"]
        QAgent -->|"trains in"| CartPole["gym.make('CartPole-v1')"]
        CartPole -->|"provides reward"| ObjectiveFunc
        ObjectiveFunc -->|"returns mean_reward"| OptunaStudy
        OptunaStudy -->|"selects next hyperparameters"| Trial
    end
    
    subgraph "Experiment Tracking"
        ObjectiveFunc -->|"logs metrics & parameters"| MLflow["mlflow.log_metric()"]
        MLflow -->|"stores"| OptunaDB["sqlite:///{OPTUNA_DB}"]
    end
```

Sources: [03_cart_pole/src/optimize_hyperparameters.py:86-145](), [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:120-145]()

## Optimization Process

The hyperparameter optimization process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant OptunaStudy as "optuna.create_study()"
    participant ObjectiveFunc as "objective()"
    participant SampleFunc as "sample_hyper_parameters()"
    participant QAgent as "QAgent"
    participant MLflow as "mlflow.start_run()"
    
    User->>OptunaStudy: Create study
    loop For each trial
        OptunaStudy->>ObjectiveFunc: Pass trial object
        ObjectiveFunc->>MLflow: Start run
        ObjectiveFunc->>SampleFunc: Get hyperparameters
        SampleFunc->>ObjectiveFunc: Return hyperparameter dict
        ObjectiveFunc->>QAgent: Create with hyperparameters
        ObjectiveFunc->>QAgent: Train(n_episodes_to_train)
        QAgent->>QAgent: evaluate(n_episodes=1000)
        ObjectiveFunc->>MLflow: log_metric('mean_reward', mean_reward)
        ObjectiveFunc->>OptunaStudy: Return mean_reward
        OptunaStudy->>OptunaStudy: Update Bayesian model
        Note over OptunaStudy: Check stopping criteria
    end
    User->>OptunaStudy: Get study.best_params
```

Sources: [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:143-178](), [03_cart_pole/src/optimize_hyperparameters.py:88-145]()

## Hyperparameter Search Space

The system optimizes a comprehensive set of hyperparameters that affect the QAgent's learning process:

### Learning Parameters
| Parameter | Type | Range/Choices |
|-----------|------|---------------|
| `learning_rate` | Continuous | 1e-5 to 1e-2 (log-uniform) |
| `discount_factor` | Categorical | 0.9, 0.95, 0.99 |
| `batch_size` | Categorical | 16, 32, 64, 128 |
| `memory_size` | Categorical | 10k, 50k, 100k |

### Neural Network Parameters
| Parameter | Type | Range/Choices |
|-----------|------|---------------|
| `nn_hidden_layers` | Categorical | [256, 256] |
| `max_grad_norm` | Categorical | 1, 10 |
| `normalize_state` | Boolean | True, False |

### Training Process Parameters
| Parameter | Type | Range/Choices |
|-----------|------|---------------|
| `freq_steps_train` | Categorical | 8, 16, 128, 256 |
| `freq_steps_update_target` | Categorical | 10, 100, 1000 |
| `n_steps_warm_up_memory` | Categorical | 1000, 5000 |
| `n_gradient_steps` | Categorical | 1, 4, 16 |

### Exploration Parameters
| Parameter | Type | Range/Choices |
|-----------|------|---------------|
| `epsilon_start` | Fixed | 0.9 |
| `epsilon_end` | Continuous | 0 to 0.2 |
| `steps_epsilon_decay` | Categorical | 1k, 10k, 100k |

Sources: [03_cart_pole/src/optimize_hyperparameters.py:17-85]()

## Implementation Details

### Hyperparameter Sampling Function

The `sample_hyper_parameters` function defines the search space for Optuna by specifying the distribution or choices for each hyperparameter:

```python
def sample_hyper_parameters(trial, force_linear_model=False):
    # Learning parameters
    learning_rate = trial.suggest_loguniform("learning_rate", 1e-5, 1e-2)
    discount_factor = trial.suggest_categorical("discount_factor", [0.9, 0.95, 0.99])
    batch_size = trial.suggest_categorical("batch_size", [16, 32, 64, 128])
    
    # Training process parameters
    freq_steps_train = trial.suggest_categorical('freq_steps_train', [8, 16, 128, 256])
    freq_steps_update_target = trial.suggest_categorical('freq_steps_update_target', [10, 100, 1000])
    
    # More parameters...
    
    # Return all parameters as a dictionary
    return {
        'learning_rate': learning_rate,
        'discount_factor': discount_factor,
        # All other parameters...
    }
```

Sources: [03_cart_pole/src/optimize_hyperparameters.py:17-85]()

### Objective Function

The `objective` function evaluates a set of hyperparameters by:
1. Creating a CartPole environment
2. Starting an MLflow run to track the experiment
3. Sampling hyperparameters using the provided trial object
4. Creating and training a QAgent with these hyperparameters
5. Evaluating the agent's performance
6. Logging metrics and parameters to MLflow
7. Returning the mean reward as the optimization target

```python
def objective(trial, force_linear_model=False, n_episodes_to_train=200):
    env_name = 'CartPole-v1'
    env = gym.make('CartPole-v1')
    
    with mlflow.start_run():
        # Generate unique agent_id and log it
        agent_id = get_agent_id(env_name)
        mlflow.log_param('agent_id', agent_id)
        
        # Sample hyperparameters
        args = sample_hyper_parameters(trial, force_linear_model=force_linear_model)
        mlflow.log_params(trial.params)
        
        # Fix seed for reproducibility
        set_seed(env, args['seed'])
        
        # Create and train agent
        agent = QAgent(env, **args)
        train(agent, env, n_episodes=n_episodes_to_train)
        
        # Evaluate performance
        rewards, steps = evaluate(agent, env, n_episodes=1000, epsilon=0.00)
        mean_reward = np.mean(rewards)
        mlflow.log_metric('mean_reward', mean_reward)
    
    return mean_reward
```

Sources: [03_cart_pole/src/optimize_hyperparameters.py:88-145]()

## Using the Hyperparameter Optimization System

### From a Python Script

The hyperparameter optimization can be run as a standalone script:

```bash
python -m src.optimize_hyperparameters --trials 100 --episodes 200 --experiment_name "my_experiment"
```

The script supports these arguments:
- `--trials`: Number of optimization trials to run
- `--episodes`: Number of episodes to train each agent
- `--force_linear_model`: Flag to use linear models only (no neural networks)
- `--experiment_name`: Name for the MLflow experiment

Sources: [03_cart_pole/src/optimize_hyperparameters.py:148-172]()

### From a Jupyter Notebook

The notebook workflow typically involves:
1. Setting up MLflow for tracking
2. Creating an Optuna study
3. Defining the objective function
4. Running the optimization
5. Retrieving and using the best hyperparameters

```python
import optuna
import mlflow
from src.optimize_hyperparameters import objective

# Connect to MLflow
mlflow.set_tracking_uri('http://localhost:5000')
mlflow.set_experiment('hyperparameter_search')

# Create Optuna study
study = optuna.create_study(
    study_name='hyperparameter_search',
    direction='maximize',
    load_if_exists=True,
    storage='sqlite:///optuna.db'
)

# Define objective function
func = lambda trial: objective(trial, force_linear_model=False, n_episodes_to_train=200)

# Optimize with stopping criteria
study.optimize(func, n_trials=1000, callbacks=[hyperparam_search_stop_callback])

# Get best parameters
best_params = study.best_params
```

Sources: [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:85-118](), [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:143-312]()

## Early Stopping Mechanism

A custom callback can stop the optimization when a reward threshold is reached, preventing unnecessary trials:

```python
class CheckHyperparamMeanRewardThreshold:
    def __init__(self, reward_threshold: float):
        self.reward_threshold = reward_threshold

    def __call__(self, study: optuna.study.Study, trial: optuna.trial.FrozenTrial) -> None:
        if trial.value >= self.reward_threshold:
            print(f'Stopping hyperparameter search because trial.value ({trial.value}) '
                  f'hit threshold ({self.reward_threshold})')
            study.stop()

# Stop when mean reward reaches 500 (perfect score for CartPole-v1)
hyperparam_search_stop_callback = CheckHyperparamMeanRewardThreshold(500.0)
```

Sources: [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:181-207]()

## Configuration and Storage

The system uses several key directories for storage:

```python
# From src/config.py
SAVED_AGENTS_DIR = root_dir / 'saved_agents'  # Stores trained agent models
TENSORBOARD_LOG_DIR = root_dir / 'tensorboard_logs'  # TensorBoard logs
OPTUNA_DB = root_dir / 'optuna.db'  # SQLite database for Optuna
MLFLOW_RUNS_DIR = root_dir / 'mlflow_runs'  # MLflow experiment tracking
```

Sources: [03_cart_pole/src/config.py:1-21]()

## Example Optimal Hyperparameters

An example of hyperparameters found to solve CartPole-v1 perfectly:

```python
{
    'batch_size': 64,
    'discount_factor': 0.99,
    'epsilon_end': 0.04236008167088738,
    'epsilon_start': 0.9,
    'freq_steps_train': 16,
    'freq_steps_update_target': 100,
    'learning_rate': 0.00042271527475284823,
    'max_grad_norm': 10,
    'memory_size': 50000,
    'n_gradient_steps': 4,
    'n_steps_warm_up_memory': 1000,
    'nn_hidden_layers': [256, 256],
    'normalize_state': False,
    'steps_epsilon_decay': 100000
}
```

Sources: [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:322-346]()

## Further Development

The current implementation uses a fixed neural network architecture of `[256, 256]`. As noted in the homework notebook, an interesting challenge would be to find the smallest neural network architecture that can still solve CartPole perfectly:

```python
# Current implementation in sample_hyper_parameters()
nn_hidden_layers = trial.suggest_categorical("nn_hidden_layers", [[256, 256]])

# Potential modification to test different architectures
nn_hidden_layers = trial.suggest_categorical("nn_hidden_layers", [
    None,  # Linear model
    [16],  # Single hidden layer with 16 neurons
    [32, 32],  # Two hidden layers with 32 neurons each
    [64, 64],
    [128, 128],
    [256, 256]
])
```

Sources: [03_cart_pole/notebooks/09_hyperparameter_search.ipynb:47-49](), [03_cart_pole/notebooks/10_homework.ipynb:15-29]()

## Integration with Google Colab

For more computational resources, the hyperparameter optimization system can be run on Google Colab while still tracking experiments with MLflow. This requires setting up an ngrok tunnel to expose the MLflow server running on your local machine.

For more details on this integration, see the [Google Colab Integration](#4.5) wiki page.

---

# Page: Google Colab Integration

# Google Colab Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/images/ngrok_example.png](03_cart_pole/images/ngrok_example.png)
- [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb](03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb)

</details>



This document describes how Google Colab is integrated with the reinforcement learning training workflow in the hands-on-rl repository, specifically focusing on hyperparameter optimization for deep reinforcement learning models using free GPU resources. This integration primarily relates to the Cart Pole environment and provides a powerful way to accelerate the process of finding optimal model parameters without requiring local GPU resources.

For information about the hyperparameter optimization system itself, see [Hyperparameter Optimization](#4.4).

## System Architecture

The Google Colab integration connects several components to enable remote hyperparameter optimization with proper tracking and visualization capabilities:

```mermaid
flowchart TD
    subgraph "Local Environment"
        MLflow["MLflow Server\n(sqlite:///mlflow.db)"]
        MLflowUI["MLflow Web UI\n(localhost:5000)"]
        Artifacts["Artifacts Storage\n(./artifacts)"]
    end
    
    subgraph "Internet"
        Ngrok["Ngrok Tunnel\n(Secure Public URL)"]
    end
    
    subgraph "Google Colab"
        Notebook["hyperparameter_search_in_google_colab.ipynb"]
        RepoClone["Repository Clone"]
        Optuna["Optuna Study"]
        ModelTraining["Agent Training Loop"]
    end
    
    MLflow --- MLflowUI
    MLflow --- Artifacts
    MLflowUI --- Ngrok
    Ngrok --- Notebook
    Notebook --- RepoClone
    Notebook --- Optuna
    Optuna --- ModelTraining
    ModelTraining --> Ngrok
    
    style Local fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Internet fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Google fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:127-144]()

## Setting Up the Environment in Google Colab

The integration begins with setting up the environment in Google Colab to work with the hands-on-rl repository:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Navigate to Cart Pole Directory"]
    B --> C["Install Requirements"]
    C --> D["Set PYTHONPATH"]
    D --> E["Ready for Training"]
```

The notebook contains automated setup code that detects if it's running in Colab and performs the necessary initialization:

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:42-71]()

## MLflow Integration for Experiment Tracking

The hyperparameter optimization process requires tracking experiments, which is done with MLflow. This involves:

1. Setting up an MLflow tracking server on your local machine
2. Creating a secure tunnel with ngrok to expose the server to the internet
3. Connecting Google Colab to this remote tracking server

```mermaid
sequenceDiagram
    participant LocalMachine as "Local Machine"
    participant Ngrok as "Ngrok Service"
    participant Colab as "Google Colab"
    participant MLflow as "MLflow Server"
    
    LocalMachine->>MLflow: Start MLflow server with SQLite backend
    LocalMachine->>Ngrok: Start ngrok tunnel on port 5000
    Ngrok-->>LocalMachine: Return public URL (e.g., https://12ab-34-56.ngrok.io)
    Colab->>Notebook: User enters ngrok URL
    Notebook->>MLflow: Set tracking URI to ngrok URL
    Notebook->>MLflow: Set experiment name
    
    Note over Colab,MLflow: During training
    Colab->>MLflow: Log parameters, metrics, and artifacts
    MLflow-->>LocalMachine: Store in local database & filesystem
```

The notebook provides clear instructions for setting up the MLflow tracking server locally and connecting to it from Colab:

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:126-191]()

## Hyperparameter Optimization Workflow

Once the environment is set up and MLflow tracking is configured, the hyperparameter optimization process can begin:

```mermaid
flowchart TD
    A["Create/Load Optuna Study"] --> B["Define Objective Function"]
    B --> C["Start Optimization"]
    C --> D["For each trial"]
    D --> E["Configure Agent with Trial Parameters"]
    E --> F["Train Agent"]
    F --> G["Evaluate Performance"]
    G --> H["Return Mean Reward as Objective Value"]
    H --> I["Check If Threshold Reached"]
    I -->|"Yes"| J["Stop Optimization"]
    I -->|"No"| D
    J --> K["Extract Best Parameters"]
    K --> L["Train Final Model with Best Parameters"]
```

The notebook defines a callback function to terminate the hyperparameter search when a specified reward threshold is reached:

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:260-280]()

## Optuna and Hyperparameter Space

The hyperparameter optimization is performed using Optuna, which intelligently explores the parameter space:

| Parameter | Type | Range/Options | Description |
|-----------|------|---------------|-------------|
| `learning_rate` | Float | Log scale | Learning rate for the optimizer |
| `discount_factor` | Float | Near 1.0 | Discount factor for future rewards |
| `batch_size` | Int | Categorical | Size of batches for training |
| `memory_size` | Int | Large values | Replay memory capacity |
| `freq_steps_train` | Int | Small values | How often to train the network |
| `freq_steps_update_target` | Int | Larger values | How often to update target network |
| `n_steps_warm_up_memory` | Int | Medium values | Steps to collect experience before training |
| `n_gradient_steps` | Int | Small values | Number of gradient updates per training step |
| `nn_hidden_layers` | List | Fixed options | Neural network architecture |
| `max_grad_norm` | Float | Range of values | Gradient clipping threshold |
| `normalize_state` | Boolean | True/False | Whether to normalize state values |
| `epsilon_start` | Float | Near 1.0 | Initial exploration rate |
| `epsilon_end` | Float | Small values | Final exploration rate |
| `steps_epsilon_decay` | Int | Large values | How quickly to decay exploration |
| `seed` | Int | Any integer | Random seed for reproducibility |

The optimization process typically runs for a specified number of trials or until a performance threshold is met.

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:198-246]()

## Code Integration Map

The following diagram maps the key code components involved in the Google Colab hyperparameter optimization workflow:

```mermaid
classDiagram
    class GoogleColabNotebook {
        +Clone repository
        +Setup environment
        +Connect to MLflow
        +Run hyperparameter search
    }
    
    class QAgent {
        +__init__(env, **hyperparameters)
        +replay()
        +learn(state, action, reward, next_state, done)
        +save_to_disk(path)
        +load_from_disk(env, path)
    }
    
    class OptunaObjective {
        +objective(trial, force_linear_model, n_episodes_to_train)
        +CheckHyperparamMeanRewardThreshold
    }
    
    class TrainingLoop {
        +train(agent, env, n_episodes, log_dir)
        +evaluate(agent, env, n_episodes, epsilon)
    }
    
    GoogleColabNotebook --> OptunaObjective: uses
    OptunaObjective --> QAgent: creates
    OptunaObjective --> TrainingLoop: calls
    QAgent --> TrainingLoop: used by
```

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:243-251](), [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:260-280]()

## Evaluating and Using the Optimized Agent

After the hyperparameter search completes, the notebook provides methods to:

1. Extract the best hyperparameters from the study
2. Train a new agent with these optimal parameters, or
3. Load a previously saved agent from a specific run

```mermaid
flowchart LR
    A["Retrieve Best Trial"] --> B["Extract Hyperparameters"]
    B --> C1["Train New Agent with Optimal Parameters"]
    B --> C2["Load Saved Agent from Best Run"]
    C1 --> D["Evaluate Agent Performance"]
    C2 --> D
```

The notebook includes code to visualize the distribution of rewards, showing how many trials achieved perfect (500) scores.

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:532-617]()

## Best Practices and Considerations

When using Google Colab for hyperparameter optimization, consider the following:

1. **Persistence**: Google Colab sessions have limited lifetimes. Make sure to:
   - Save important models and checkpoints
   - Log all metrics and artifacts to MLflow

2. **Resource Constraints**:
   - Colab provides limited GPU time per day
   - Training may be interrupted if the session exceeds time limits

3. **Connection Stability**:
   - The ngrok tunnel needs to remain active throughout training
   - Consider using ngrok's persistent tunnels if available

4. **Training Time**:
   - Configure appropriate thresholds to stop optimization when satisfactory performance is reached
   - Use smaller search spaces initially to identify promising regions

Sources: [03_cart_pole/notebooks/11_hyperparameter_search_in_google_colab.ipynb:260-280]()

## Conclusion

The Google Colab integration provides a powerful way to leverage free GPU resources for hyperparameter optimization in reinforcement learning. By combining Colab with Optuna for intelligent parameter search and MLflow for experiment tracking, you can efficiently develop and optimize RL agents without requiring expensive local hardware.

---

# Page: Lunar Lander Environment (Policy Gradients)

# Lunar Lander Environment (Policy Gradients)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04_lunar_lander/README.md](04_lunar_lander/README.md)
- [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb](04_lunar_lander/notebooks/01_random_agent_baseline.ipynb)
- [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb](04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb)
- [04_lunar_lander/requirements.txt](04_lunar_lander/requirements.txt)
- [04_lunar_lander/saved_agents/readme.md](04_lunar_lander/saved_agents/readme.md)
- [04_lunar_lander/tensorboard_logs/readme.md](04_lunar_lander/tensorboard_logs/readme.md)

</details>



This document provides a comprehensive overview of the Lunar Lander environment implementation in the hands-on-rl repository, focusing on the policy gradient methods used to solve this challenging control problem. This module represents the most advanced reinforcement learning technique covered in the course, building upon the knowledge from earlier environments such as Cart Pole (see [Cart Pole Environment (Q-Learning)](#4)).

## Overview of Lunar Lander

The Lunar Lander environment tasks an agent with safely landing a spacecraft on the lunar surface. This environment requires more sophisticated control strategies than previous environments, making it an ideal candidate for demonstrating policy gradient methods.

```mermaid
graph TD
    subgraph "Lunar Lander Environment"
        LL["LunarLander-v2"] --> |"8D state"| Agent
        Agent --> |"4 discrete actions"| LL
        LL --> |"reward"| Agent
    end
    
    subgraph "Agent Components"
        Agent --> Policy["Policy Network"]
        Policy --> |"stochastic policy"| Actions["Action Distribution"]
        Actions --> |"sample"| FinalAction["Selected Action"]
    end
    
    subgraph "Learning Process"
        Trajectory["Trajectory Collection"] --> |"states, actions, rewards"| GradientCalc["Policy Gradient Calculation"]
        GradientCalc --> |"update"| Policy
    end
```

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:59-66](), [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:56-57]()

## Environment Specifications

The Lunar Lander environment (`LunarLander-v2`) from OpenAI Gym presents a challenging control task with the following characteristics:

| Component | Description |
|-----------|-------------|
| **State Space** | 8-dimensional vector including position, velocity, angle, and leg contact information |
| **Action Space** | 4 discrete actions: do nothing, fire left engine, fire main engine, fire right engine |
| **Reward System** | +100 for landing, -100 for crashing, fuel usage penalties, and shaping rewards for approaching the landing pad |
| **Episode Termination** | Landing safely, crashing, or flying out of bounds |
| **Success Criteria** | Landing safely with a total reward of 200+ points |

The environment is considered solved when the agent achieves an average reward of 200+ over 100 consecutive episodes.

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:65-66]()

## Random Agent Baseline

Before implementing sophisticated algorithms, a random agent provides performance baseline. The random agent simply selects actions uniformly at random without considering the state of the environment.

```mermaid
classDiagram
    class RandomAgent {
        +env
        +act(state) : int
    }
    
    note for RandomAgent "Returns random action from env.action_space"
```

The random agent performs poorly, achieving:
- Average reward: approximately -200
- Success rate: 0%

This baseline establishes the difficulty of the task and provides a lower bound for evaluating more sophisticated approaches.

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:84-97](), [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:125-168]()

## Policy Gradient Approach

The repository implements the Vanilla Policy Gradient (VPG) approach with two variations for computing gradient weights:

1. **Rewards as weights**: Uses the raw episode rewards to weight policy gradients
2. **Rewards-to-go as weights**: Uses future rewards from each timestep to weight policy gradients, which often provides better learning signals

```mermaid
graph LR
    subgraph "VPGAgent Implementation"
        PolicyNet["PolicyNetwork"] --> |"forward"| ActionProbs["Action Probabilities"]
        ActionProbs --> |"sample"| Actions["Selected Actions"]
        
        Trajectory["Trajectories (s,a,r)"] --> |"compute"| GradientWeights["Gradient Weights"]
        
        GradientWeights --> |"options"| RawRewards["Rewards as Weights"]
        GradientWeights --> |"options"| RTG["Rewards-to-Go as Weights"]
        
        RawRewards --> PolicyGradient["Policy Gradient"]
        RTG --> PolicyGradient
        
        PolicyGradient --> |"update"| PolicyNet
    end
```

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:89-96]()

## Policy Network Architecture

The policy network is a neural network that maps states to action probabilities. The implementation uses a simple feed-forward architecture:

```mermaid
graph LR
    Input["Input Layer (8)"] --> |"Linear + ReLU"| H1["Hidden Layer (16)"]
    H1 --> |"Linear + ReLU"| H2["Hidden Layer (16)"]
    H2 --> |"Linear"| Output["Output Layer (4)"]
    Output --> |"Softmax"| ActionProbs["Action Probabilities"]
```

The network architecture consists of:
- Input layer: 8 neurons (matching the state dimension)
- Two hidden layers: 16 neurons each with ReLU activation
- Output layer: 4 neurons (matching the action space)
- Softmax activation on outputs to produce action probabilities

Network parameters total 484, as shown in the notebook output.

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:77-96]()

## Training Process

The training process for policy gradients involves:

1. Collecting trajectories (state, action, reward sequences) by executing the current policy
2. Computing returns (total rewards or rewards-to-go) for each timestep
3. Computing policy gradients using these returns as weights
4. Updating the policy network via gradient ascent
5. Evaluating the updated policy periodically

```mermaid
sequenceDiagram
    participant A as VPGAgent
    participant P as PolicyNetwork
    participant E as Environment
    participant L as TensorBoard Logger
    
    A->>P: Initialize network parameters
    loop Each epoch
        A->>E: Collect trajectory using current policy
        E->>A: Return states, actions, rewards
        A->>A: Compute gradient weights (rewards or rewards-to-go)
        A->>P: Compute policy gradient and update network
        A->>E: Evaluate updated policy
        E->>A: Return evaluation metrics
        A->>L: Log metrics (reward, loss)
    end
    A->>A: Save best policy
```

Key hyperparameters include:
- Learning rate: 3e-3
- Hidden layer sizes: [16, 16]
- Gradient weights: 'rewards' or 'rewards-to-go'

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:142-860]()

## Evaluation and Logging

The training process includes robust logging and evaluation mechanisms:

1. **Regular Evaluation**: Every 10 epochs, the agent is evaluated over 100 episodes to compute average reward and success rate.
2. **TensorBoard Integration**: Training metrics are logged to TensorBoard, allowing real-time visualization of learning progress.
3. **Model Saving**: The best performing model (based on average reward) is saved for later use.

```mermaid
graph TD
    Training["Training Loop"] --> |"metrics"| Logger["TensorBoard Logger"]
    Training --> |"best model"| ModelSaver["Model Saver"]
    Training --> |"every 10 epochs"| Evaluation["Evaluation Loop"]
    Evaluation --> |"success rate, avg reward"| Logger
    
    Logger --> |"writes to"| LogDir["tensorboard_logs/"]
    ModelSaver --> |"saves to"| ModelDir["saved_agents/"]
```

The model is evaluated on:
- Average reward over 100 episodes
- Success rate (percentage of successful landings)

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:126-132](), [04_lunar_lander/tensorboard_logs/readme.md:1-2](), [04_lunar_lander/saved_agents/readme.md:1]()

## Performance and Results

With vanilla policy gradient using rewards as weights, the agent shows steady improvement but struggles to achieve consistent successful landings. Training for 300+ epochs produces:

- Starting performance: Average reward around -200, 0% success rate
- After training: Average reward improves to around -150, with occasional but inconsistent successful landings

Using rewards-to-go as weights typically provides better and more stable learning compared to raw rewards, though both approaches require significant training time to master the lunar landing task.

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:152-860]()

## System Integration

The Lunar Lander implementation integrates with other repository components through:

1. **Environment Interface**: Standard OpenAI Gym interface for environment interactions
2. **Logging Infrastructure**: TensorBoard integration for visualizing training progress
3. **Model Saving**: Consistent API for saving and loading trained agents
4. **Utility Functions**: Shared utilities for training, evaluation, and visualization

```mermaid
graph TD
    subgraph "Lunar Lander Module"
        VPG["VPGAgent"] --> Gym["OpenAI Gym Interface"]
        VPG --> PolicyNet["Policy Network"]
        VPG --> Logger["TensorBoard Logger"]
        VPG --> ModelIO["Model Saving/Loading"]
    end
    
    subgraph "Common Components"
        Utils["Utility Functions"] --> Train["Training Loops"]
        Utils --> Eval["Evaluation Functions"]
        Utils --> Log["Logging Utilities"]
    end
    
    VPG --> Utils
```

Sources: [04_lunar_lander/README.md:1-87](), [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:89-132]()

## Conclusion

The Lunar Lander environment with Policy Gradients represents the most advanced reinforcement learning implementation in the repository. This approach demonstrates:

1. The transition from value-based methods (previous modules) to policy-based methods
2. Direct optimization of the policy function via gradient ascent
3. The importance of proper credit assignment in reinforcement learning (rewards vs. rewards-to-go)
4. Neural network architecture for policy representation in complex control tasks

For more detailed implementations of specific components, see the subsequent pages on [Policy Network Architecture](#5.1) and [Vanilla Policy Gradient Implementation](#5.2).

---

# Page: Policy Network Architecture

# Policy Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04_lunar_lander/images/policy_network.svg](04_lunar_lander/images/policy_network.svg)
- [04_lunar_lander/src/config.py](04_lunar_lander/src/config.py)
- [04_lunar_lander/src/evaluation.py](04_lunar_lander/src/evaluation.py)
- [04_lunar_lander/src/model_factory.py](04_lunar_lander/src/model_factory.py)
- [04_lunar_lander/src/utils.py](04_lunar_lander/src/utils.py)
- [04_lunar_lander/src/viz.py](04_lunar_lander/src/viz.py)
- [04_lunar_lander/src/vpg_agent.py](04_lunar_lander/src/vpg_agent.py)

</details>



## Purpose and Scope

This document describes the architecture and implementation of the policy network used in the Lunar Lander environment. The policy network is a core component of the Policy Gradient algorithm, specifically the Vanilla Policy Gradient (VPG) implementation in this project. It maps state observations to action probabilities, enabling the agent to make decisions in the environment. 

For details on the complete VPG algorithm implementation, see [Vanilla Policy Gradient Implementation](#5.2).

## Architecture Overview

The policy network in our implementation is a feed-forward neural network that takes state observations from the Lunar Lander environment as input and outputs logits (unnormalized probabilities) for each possible action.

### Input Layer

The input layer accepts 8 state features from the Lunar Lander environment:

1. `x` - horizontal position
2. `y` - vertical position
3. `vx` - horizontal velocity
4. `vy` - vertical velocity
5. `θ` (theta) - angle of the lander
6. `ω` (omega) - angular velocity
7. `leg1` - boolean indicating if the first leg has contact
8. `leg2` - boolean indicating if the second leg has contact

### Hidden Layers

The network uses configurable hidden layers with ReLU activation functions. By default, the implementation uses a single hidden layer with 32 units, but this is customizable through the `hidden_layers` parameter.

### Output Layer

The output layer consists of 4 units corresponding to the possible actions in the Lunar Lander environment:

1. Do nothing
2. Fire left engine
3. Fire main engine
4. Fire right engine

The output values are logits that are passed through a softmax function (via PyTorch's Categorical distribution) to obtain action probabilities.

### Network Diagram

```mermaid
flowchart TD
    subgraph "State Inputs"
        x["x (position)"]
        y["y (position)"]
        vx["vx (horizontal velocity)"]
        vy["vy (vertical velocity)"]
        theta["θ (angle)"]
        omega["ω (angular velocity)"]
        leg1["leg1 (contact)"]
        leg2["leg2 (contact)"]
    end

    subgraph "Hidden Layer"
        h1["Hidden Units (default: 32)"]
    end

    subgraph "Output Layer (Actions)"
        a0["Do nothing"]
        a1["Fire left engine"]
        a2["Fire main engine"]
        a3["Fire right engine"]
    end

    x --> h1
    y --> h1
    vx --> h1
    vy --> h1
    theta --> h1
    omega --> h1
    leg1 --> h1
    leg2 --> h1

    h1 --> a0
    h1 --> a1
    h1 --> a2
    h1 --> a3
```

Sources: [04_lunar_lander/images/policy_network.svg](), [04_lunar_lander/src/vpg_agent.py:48-55](), [04_lunar_lander/src/model_factory.py:7-38]()

## Implementation Details

### Network Creation

The policy network is created using PyTorch's neural network modules. The model is built dynamically based on the specified hidden layers configuration through the `get_model` function in the model factory.

```mermaid
flowchart LR
    start["Input Parameters:
    - input_dim (8)
    - output_dim (4)
    - hidden_layers (e.g., [32])"]
    
    check{"Hidden Layers
    Specified?"}
    
    linear["Create Linear Model:
    nn.Linear(input_dim, output_dim)"]
    
    nn["Create Neural Network:
    - Input Layer
    - Hidden Layers with ReLU
    - Output Layer"]
    
    model["Return PyTorch Model"]
    
    start --> check
    check -- "No" --> linear
    check -- "Yes" --> nn
    linear --> model
    nn --> model
```

Sources: [04_lunar_lander/src/model_factory.py:7-38]()

The network is initialized in the `VPGAgent` class constructor:

```python
self.policy_net = get_model(input_dim=self.obs_dim,
                            output_dim=self.act_dim,
                            hidden_layers=hidden_layers)
```

Sources: [04_lunar_lander/src/vpg_agent.py:52-54]()

### Action Selection

The action selection process follows these steps:

1. The current state observation is converted to a PyTorch tensor.
2. The state tensor is passed through the policy network to get logits.
3. The logits are used to create a Categorical distribution.
4. An action is sampled from this distribution.

```mermaid
sequenceDiagram
    participant Environment
    participant Agent
    participant PolicyNetwork
    participant Categorical

    Environment->>Agent: State observation
    Agent->>PolicyNetwork: Forward pass(state)
    PolicyNetwork->>Agent: Logits
    Agent->>Categorical: Create distribution(logits)
    Categorical->>Agent: Distribution
    Agent->>Categorical: Sample action
    Categorical->>Agent: Action
    Agent->>Environment: Perform action
```

Sources: [04_lunar_lander/src/vpg_agent.py:70-74](), [04_lunar_lander/src/vpg_agent.py:233-238]()

The actual code implementation is concise:

```python
def act(self, obs: torch.Tensor):
    """
    Action selection function (outputs int actions, sampled from policy)
    """
    return self._get_policy(obs).sample().item()

def _get_policy(self, obs):
    """
    Get action distribution given the current policy
    """
    logits = self.policy_net(obs)
    return Categorical(logits=logits)
```

Sources: [04_lunar_lander/src/vpg_agent.py:70-74](), [04_lunar_lander/src/vpg_agent.py:233-238]()

## Training Process

The policy network is trained using policy gradient methods. The key distinction in this implementation is the choice between two types of gradient weights:

1. **Rewards** - Using the total episode return to weight each log probability
2. **Rewards-to-go** - Using the sum of rewards from the current timestep onwards

```mermaid
flowchart TD
    subgraph "Training Process"
        collect["Collect Trajectories:
        - States
        - Actions
        - Rewards"]
        
        compute["Compute Gradient Weights:
        - 'rewards': Total episode return
        - 'rewards-to-go': Sum of future rewards"]
        
        loss["Compute Loss:
        -(log_prob * weights).mean()"]
        
        update["Update Parameters:
        - Compute gradients
        - Apply Adam optimizer"]
    end
    
    collect --> compute
    compute --> loss
    loss --> update
    update --> collect
```

Sources: [04_lunar_lander/src/vpg_agent.py:190-196](), [04_lunar_lander/src/vpg_agent.py:229-231]()

The loss function is defined as:

```python
def _compute_loss(self, obs, act, weights):
    logp = self._get_policy(obs).log_prob(act)
    return -(logp * weights).mean()
```

This represents the policy gradient objective, where the goal is to maximize the weighted log probabilities of selected actions.

Sources: [04_lunar_lander/src/vpg_agent.py:229-231]()

## Configuration Options

The policy network architecture and training can be configured through several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `hidden_layers` | `[32]` | List of integers specifying sizes of hidden layers |
| `learning_rate` | `3e-4` | Learning rate for Adam optimizer |
| `gradient_weights` | `'rewards'` | Method for weighting gradient updates (`'rewards'` or `'rewards-to-go'`) |
| `batch_size` | `4000` | Number of environment steps per policy update |
| `n_policy_updates` | `1000` | Number of policy gradient updates |

Sources: [04_lunar_lander/src/vpg_agent.py:35-41](), [04_lunar_lander/src/vpg_agent.py:76-84]()

## Integration with Overall System

The policy network is part of the larger reinforcement learning system in the project. Here's how it fits into the complete workflow:

```mermaid
flowchart TD
    subgraph "Lunar Lander Environment"
        env["gym.make('LunarLander-v2')"]
    end
    
    subgraph "VPG Agent"
        policy["Policy Network"]
        optimizer["Adam Optimizer"]
        
        subgraph "Training Loop"
            collect["Collect Trajectories"]
            update["Update Parameters"]
            evaluate["Evaluate Agent"]
            save["Save Best Model"]
        end
    end
    
    subgraph "Evaluation & Visualization"
        eval["evaluate()"]
        viz["show_video()"]
    end
    
    env -- "states, rewards" --> policy
    policy -- "actions" --> env
    
    collect --> policy
    policy --> update
    update --> policy
    evaluate --> policy
    policy --> evaluate
    evaluate --> save
    
    policy --> eval
    eval --> viz
```

Sources: [04_lunar_lander/src/vpg_agent.py:76-123](), [04_lunar_lander/src/evaluation.py:7-39](), [04_lunar_lander/src/viz.py:30-69]()

## Persistence

The policy network can be saved to disk and later loaded for evaluation or continued training:

```mermaid
flowchart LR
    train["Training Process"]
    save["save_to_disk()"]
    model["Model File"]
    hparams["hparams.json"]
    load["load_from_disk()"]
    eval["Evaluation"]
    
    train --> save
    save --> model
    save --> hparams
    model --> load
    hparams --> load
    load --> eval
```

Sources: [04_lunar_lander/src/vpg_agent.py:240-271](), [04_lunar_lander/src/config.py:5-6]()

## Summary

The policy network architecture in the Lunar Lander environment is a flexible feed-forward neural network that maps state observations to action probabilities. It's trained using policy gradient methods with configurable hyperparameters. The network serves as the decision-making component of the reinforcement learning agent, enabling it to learn optimal control strategies for landing the lunar module.

---

# Page: Vanilla Policy Gradient Implementation

# Vanilla Policy Gradient Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04_lunar_lander/images/policy_network.svg](04_lunar_lander/images/policy_network.svg)
- [04_lunar_lander/notebooks/03_vanilla_policy_gradient_with_rewards_to_go_as_weights.ipynb](04_lunar_lander/notebooks/03_vanilla_policy_gradient_with_rewards_to_go_as_weights.ipynb)
- [04_lunar_lander/src/vpg_agent.py](04_lunar_lander/src/vpg_agent.py)

</details>



This document details the implementation of the Vanilla Policy Gradient (VPG) algorithm in the Lunar Lander environment. VPG is a fundamental policy-based reinforcement learning algorithm that directly optimizes a parametrized policy using gradient ascent. For information about the policy network architecture, see [Policy Network Architecture](#5.1).

## Overview

The VPG implementation includes two variants of policy gradient weighting:
1. **Basic rewards** - Using the total episode return for all actions in an episode
2. **Rewards-to-go** - Using the sum of rewards after each action is taken

The implementation follows the standard policy gradient approach of sampling trajectories from the environment, calculating policy gradient estimates, and updating the policy parameters.

```mermaid
flowchart TD
    A["Environment<br>(LunarLander-v2)"] -->|"state st"| B["VPG Agent"]
    B -->|"action at"| A
    A -->|"reward rt, next state st+1"| B
    
    subgraph "VPG Agent Components"
        B --> C["Policy Network<br>(Stochastic Policy)"]
        D["Trajectory Collection"] --> E["Policy Gradient Calculation"]
        E --> F["Parameter Updates<br>(Adam Optimizer)"]
        F --> C
    end
```

Sources: [04_lunar_lander/src/vpg_agent.py:33-239]()

## VPG Agent Implementation

The core of the implementation is the `VPGAgent` class, which handles policy network definition, trajectory collection, parameter updates, and evaluation.

### Key Components

1. **Policy Network**: A neural network that maps states to action probabilities
2. **Trajectory Collection**: Gathering state-action-reward sequences using the current policy
3. **Gradient Weighting**: Two methods for weighting gradients (basic rewards or rewards-to-go)
4. **Policy Parameter Updates**: Gradient ascent using Adam optimizer

```mermaid
classDiagram
    class VPGAgent {
        +policy_net
        +optimizer
        +gradient_weights
        +act(obs)
        +train(n_policy_updates, batch_size)
        +evaluate(n_episodes)
        -_collect_trajectories(n_samples)
        -_update_parameters(states, actions, weights)
        -_compute_loss(obs, act, weights)
        -_get_policy(obs)
    }
    
    class RewardToGo {
        <<function>>
        +reward_to_go(rewards)
    }
    
    VPGAgent --> RewardToGo: uses
```

Sources: [04_lunar_lander/src/vpg_agent.py:33-239]()

### Initialization

The `VPGAgent` is initialized with:
- Environment name (default: 'LunarLander-v2')
- Learning rate (default: 3e-4)
- Hidden layer sizes (default: [32])
- Gradient weighting method (options: 'rewards' or 'rewards-to-go')

```python
vpg_agent = VPGAgent(
    env_name=args.env,
    gradient_weights=args.gradient_weights,
    learning_rate=args.lr,
    hidden_layers=args.hidden_layers,
)
```

Sources: [04_lunar_lander/src/vpg_agent.py:35-68](), [04_lunar_lander/src/vpg_agent.py:286-291]()

## Training Process

The training process follows these steps:

1. **Collect trajectories** using the current policy
2. **Calculate policy gradient weights** using either full episode rewards or rewards-to-go
3. **Update policy parameters** using gradient ascent
4. **Evaluate** periodically and save best-performing models

```mermaid
flowchart TD
    A["Initialize Policy Network<br>and Parameters"] --> B["Collect Trajectories<br>(States, Actions, Rewards)"]
    B --> C["Calculate Weights<br>(Rewards or Rewards-to-Go)"]
    C --> D["Compute Policy<br>Gradient Loss"]
    D --> E["Update Policy<br>Parameters (Adam)"]
    E --> F{"End Training?"}
    F -->|"No"| B
    F -->|"Yes"| G["Return Trained Policy"]
    
    H["Periodic Evaluation<br>(Every freq_eval iterations)"] -.-> E
    I["Save Best Model<br>Based on Evaluation"] -.-> H
```

Sources: [04_lunar_lander/src/vpg_agent.py:76-123](), [04_lunar_lander/src/vpg_agent.py:155-207](), [04_lunar_lander/src/vpg_agent.py:209-227]()

### Trajectory Collection

The agent collects trajectories by interacting with the environment using its current policy:

1. Reset the environment to get initial state
2. Take actions according to the policy
3. Record states, actions, and rewards
4. Continue until enough samples are collected
5. Process rewards based on the gradient weighting method

Sources: [04_lunar_lander/src/vpg_agent.py:155-207]()

### Policy Gradient Calculation

The policy gradient loss is calculated as:

```
loss = -mean(log_prob(action|state) * weights)
```

Where:
- `log_prob(action|state)` is the log probability of taking the action in the state according to the policy
- `weights` are either the total episode rewards or rewards-to-go, depending on the weighting method

This loss is used to update the policy parameters with gradient ascent.

Sources: [04_lunar_lander/src/vpg_agent.py:229-231]()

## Rewards-to-Go vs Basic Rewards

The implementation supports two methods for weighting the policy gradient:

1. **Basic Rewards** - Every action in an episode receives the same weight: the total episode return
2. **Rewards-to-Go** - Each action's weight is the sum of rewards obtained after taking that action

```mermaid
flowchart LR
    subgraph "Basic Rewards"
        A1["Action 1<br>r=1"] -->|"Weight = 8"| B1["Action 2<br>r=2"] 
        B1 -->|"Weight = 8"| C1["Action 3<br>r=5"]
        C1 -->|"Weight = 8"| D1["Total<br>Return = 8"]
    end
    
    subgraph "Rewards-to-Go"
        A2["Action 1<br>r=1"] -->|"Weight = 8"| B2["Action 2<br>r=2"]
        B2 -->|"Weight = 7"| C2["Action 3<br>r=5"]
        C2 -->|"Weight = 5"| D2["Total<br>Return = 8"]
    end
```

The rewards-to-go function calculates these weights:

```python
def reward_to_go(rews):
    n = len(rews)
    rtgs = np.zeros_like(rews)
    for i in reversed(range(n)):
        rtgs[i] = rews[i] + (rtgs[i+1] if i+1 < n else 0)
    return rtgs
```

This difference is implemented in the gradient weights calculation:

```python
if self.gradient_weights == 'rewards':
    # the weight for each logprob(a|s) is the total reward for the episode
    batch_weights += [ep_ret] * ep_len
elif self.gradient_weights == 'rewards-to-go':
    # the weight for each logprob(a|s) is the total reward AFTER the action is taken
    batch_weights += list(reward_to_go(ep_rews))
```

Sources: [04_lunar_lander/src/vpg_agent.py:24-30](), [04_lunar_lander/src/vpg_agent.py:190-198]()

## Policy Network and Action Selection

The policy network is a neural network that maps states to unnormalized action probabilities (logits). Actions are sampled from this distribution during training and evaluation.

```mermaid
flowchart LR
    A["State<br>(8 dimensions)"] --> B["Policy Network<br>(Hidden Layers)"]
    B --> C["Action Logits<br>(4 actions)"]
    C --> D["Categorical<br>Distribution"]
    D --> E["Sample Action"]
    
    subgraph "State Components"
        X["x"] & Y["y"] & VX["vx"] & VY["vy"] & THETA["θ"] & OMEGA["ω"] & LEG1["leg1"] & LEG2["leg2"]
    end
    
    subgraph "Action Space"
        DO_NOTHING["do nothing"] & FIRE_LEFT["fire left engine"] & FIRE_MAIN["fire main engine"] & FIRE_RIGHT["fire right engine"]
    end
```

Sources: [04_lunar_lander/src/vpg_agent.py:70-74](), [04_lunar_lander/src/vpg_agent.py:233-238](), [04_lunar_lander/images/policy_network.svg]()

Action selection is performed by:
1. Passing the observation through the policy network to get logits
2. Creating a categorical distribution from these logits
3. Sampling an action from this distribution

```python
def act(self, obs: torch.Tensor):
    """
    Action selection function (outputs int actions, sampled from policy)
    """
    return self._get_policy(obs).sample().item()

def _get_policy(self, obs):
    """
    Get action distribution given the current policy
    """
    logits = self.policy_net(obs)
    return Categorical(logits=logits)
```

Sources: [04_lunar_lander/src/vpg_agent.py:70-74](), [04_lunar_lander/src/vpg_agent.py:233-238]()

## Evaluation and Model Persistence

The VPG implementation includes methods for:

1. **Evaluation**: Testing the agent on a fixed set of episodes
2. **Model Saving**: Persisting the best model based on evaluation performance
3. **Model Loading**: Loading a saved model for later use

```mermaid
flowchart TD
    A["Evaluate Agent<br>(n_episodes)"] --> B["Collect Episode<br>Statistics"]
    B --> C["Calculate Average<br>Reward and Success Rate"]
    C --> D{"Is Best<br>Model?"}
    D -->|"Yes"| E["Save to Disk"]
    D -->|"No"| F["Continue Training"]
    
    G["Load From Disk"] --> H["Load Hyperparameters"]
    H --> I["Recreate Agent"]
    I --> J["Load Network Weights"]
    J --> K["Return Ready-to-Use Agent"]
```

Sources: [04_lunar_lander/src/vpg_agent.py:124-153](), [04_lunar_lander/src/vpg_agent.py:240-270]()

During evaluation, the agent:
1. Runs for a specified number of episodes
2. Records total rewards and success rates
3. Returns these metrics for comparison with previous models

The agent can be saved to disk with its hyperparameters and network weights, and later loaded for evaluation or continued training.

Sources: [04_lunar_lander/src/vpg_agent.py:240-270]()

## Command-line Interface

The implementation includes a command-line interface for training agents with different configurations:

```
python -m 04_lunar_lander.src.vpg_agent --env LunarLander-v2 --n_policy_updates 1000 --batch_size 4000 --gradient_weights rewards-to-go --lr 3e-4 --hidden_layers 64 64 --freq_eval 10
```

Key arguments:
- `--env`: Environment name
- `--n_policy_updates`: Number of policy updates to perform
- `--batch_size`: Number of environment steps per update
- `--gradient_weights`: Weighting method ('rewards' or 'rewards-to-go')
- `--lr`: Learning rate
- `--hidden_layers`: Sizes of hidden layers in the policy network
- `--freq_eval`: Frequency of evaluation during training

Sources: [04_lunar_lander/src/vpg_agent.py:275-311]()

---

# Page: Common Components and Utilities

# Common Components and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_mountain_car/src/loops.py](02_mountain_car/src/loops.py)
- [02_mountain_car/src/momentum_agent.py](02_mountain_car/src/momentum_agent.py)
- [02_mountain_car/src/random_agent.py](02_mountain_car/src/random_agent.py)
- [02_mountain_car/src/sarsa_agent.py](02_mountain_car/src/sarsa_agent.py)
- [04_lunar_lander/src/config.py](04_lunar_lander/src/config.py)
- [04_lunar_lander/src/evaluation.py](04_lunar_lander/src/evaluation.py)
- [04_lunar_lander/src/model_factory.py](04_lunar_lander/src/model_factory.py)
- [04_lunar_lander/src/utils.py](04_lunar_lander/src/utils.py)
- [04_lunar_lander/src/viz.py](04_lunar_lander/src/viz.py)

</details>



This page documents the shared components, utilities, and design patterns used across the different environments in the hands-on-rl repository. Rather than reinventing the wheel for each new environment, the codebase leverages common abstractions and utilities to maintain consistency and reduce code duplication.

For environment-specific implementations, see the respective wiki pages for [Taxi Environment (Q-Learning)](#2), [Mountain Car Environment (SARSA)](#3), [Cart Pole Environment (Q-Learning)](#4), and [Lunar Lander Environment (Policy Gradients)](#5).

## Agent Interface

All reinforcement learning agents in the repository follow a consistent interface pattern, regardless of the specific algorithm implemented.

```mermaid
classDiagram
    class BaseAgent {
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class RandomAgent {
        -env
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class MomentumAgent {
        -env
        -valley_position
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
    }
    
    class SarsaAgent {
        -env
        -q_table
        -alpha
        -gamma
        +get_action(state, epsilon) : int
        +update_parameters(state, action, reward, next_state, epsilon) : void
        -_init_q_table() : np.array
        -_discretize_state(state) : np.array
    }
    
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- MomentumAgent
    BaseAgent <|-- SarsaAgent
```

Sources: [02_mountain_car/src/random_agent.py:1-22](), [02_mountain_car/src/momentum_agent.py:1-29](), [02_mountain_car/src/sarsa_agent.py:1-60]()

The `BaseAgent` interface requires two principal methods:

1. `get_action(state, epsilon)`: Determines the next action based on the current state and an exploration parameter
2. `update_parameters(state, action, reward, next_state, epsilon)`: Updates the agent's internal parameters based on the transition

Each agent implements these methods differently:
- `RandomAgent`: Selects actions randomly without considering the state
- `MomentumAgent`: Uses a simple rule-based policy based on car velocity
- `SarsaAgent`: Implements the SARSA algorithm with a Q-table for action selection and parameter updates

## Training and Evaluation Loops

The codebase provides standardized training and evaluation loops that work with any agent implementing the `BaseAgent` interface.

```mermaid
flowchart TD
    subgraph "train(agent, env, n_episodes, epsilon)"
        A["Initialize metrics"] --> B["For each episode"]
        B --> C["Reset environment"]
        C --> D["For each step"]
        D --> E["Get action from agent"]
        E --> F["Take step in environment"]
        F --> G["Update agent parameters"]
        G --> H["Update metrics"]
        H --> I{"Episode done?"}
        I -->|"No"| D
        I -->|"Yes"| J["Update episode metrics"]
        J --> K{"All episodes done?"}
        K -->|"No"| B
        K -->|"Yes"| L["Return metrics"]
    end
    
    subgraph "evaluate(agent, env, n_episodes, epsilon)"
        M["Similar flow to train()\nbut may skip parameter updates"]
    end
```

Sources: [02_mountain_car/src/loops.py:6-50](), [02_mountain_car/src/loops.py:53-92](), [04_lunar_lander/src/evaluation.py:7-40]()

Key features of these loops:

- **Training Loop**: 
  - Executes episodes, collecting rewards and other metrics
  - Handles dynamically changing exploration rate (epsilon)
  - Updates agent parameters during training

- **Evaluation Loop**: 
  - Similar to training but typically runs with fixed parameters
  - May or may not update agent parameters (depending on implementation)
  - Used to assess final performance or during hyperparameter tuning

Both loops return metrics that can be used for performance evaluation and visualization.

## Utility Functions

The codebase contains various utility functions that provide common functionality across different environments.

```mermaid
graph TD
    subgraph "Agent Management"
        A["get_agent_id"] --> B["Generate unique agent ID"]
        C["get_model_path"] --> D["Get save path for model"]
    end
    
    subgraph "Training Utilities"
        E["set_seed"] --> F["Set random seeds for reproducibility"]
        G["get_logger"] --> H["Get TensorBoard logger"]
    end
    
    subgraph "Model Utilities"
        I["get_model"] --> J["Create neural network model"]
        K["get_num_model_parameters/count_parameters"] --> L["Count trainable parameters"]
    end
    
    subgraph "Visualization"
        M["make_video"] --> N["Record agent performance"]
        O["show_video"] --> P["Display agent performance"]
    end
```

Sources: [04_lunar_lander/src/utils.py:18-72](), [04_lunar_lander/src/model_factory.py:7-42](), [04_lunar_lander/src/viz.py:13-69]()

Key utility functions include:

- **Agent Management**:
  - `get_agent_id`: Generates a unique ID for each new agent
  - `get_model_path`: Determines where to save model artifacts

- **Training Utilities**:
  - `set_seed`: Ensures reproducibility by setting random seeds across libraries
  - `get_logger`: Creates a TensorBoard logger for tracking metrics

- **Model Utilities**:
  - `get_model`: Factory function to create neural network models with configurable architectures
  - `get_num_model_parameters`/`count_parameters`: Counts trainable parameters in a model

- **Visualization**:
  - `make_video`: Records a video of an agent's performance
  - `show_video`: Displays an agent's performance in real-time

## Configuration Management

The codebase uses a consistent approach to configuration management across environments.

```mermaid
graph TB
    subgraph "Configuration Structure"
        A["config.py"] --> B["Define directory constants"]
        B --> C["SAVED_AGENTS_DIR"]
        B --> D["TENSORBOARD_LOG_DIR"]
        A --> E["Create directories if they don't exist"]
    end
    
    subgraph "Configuration Usage"
        F["Other modules"] --> G["Import constants from config.py"]
        G --> H["Use constants for file paths"]
        H --> I["Consistent file structure across environments"]
    end
```

Sources: [04_lunar_lander/src/config.py:1-21](), [04_lunar_lander/src/utils.py:11-72]()

Key aspects of configuration management:

- **Directory Constants**: 
  - `SAVED_AGENTS_DIR`: Directory for saving trained agents
  - `TENSORBOARD_LOG_DIR`: Directory for TensorBoard logs
  
- **Directory Creation**: 
  - Directories are created if they don't exist
  - Ensures consistent file structure across runs

- **Path Generation**:
  - Functions like `get_model_path` use these constants to generate appropriate paths
  - Promotes consistency in how files are organized and accessed

## Baseline Agents

The repository includes baseline agents that provide reference implementations and performance benchmarks.

```mermaid
graph LR
    subgraph "Baseline Agents"
        A["RandomAgent"] --> B["Selects actions randomly"]
        C["MomentumAgent"] --> D["Simple rule-based policy"]
    end
    
    subgraph "Purpose"
        E["Performance baseline"] --> F["Compare against learning agents"]
        G["Debugging"] --> H["Verify environment setup"]
        I["Sanity check"] --> J["Confirm learning agents outperform baselines"]
    end
```

Sources: [02_mountain_car/src/random_agent.py:1-22](), [02_mountain_car/src/momentum_agent.py:1-29]()

Key baseline agents:

- **RandomAgent**: 
  - Selects actions randomly from the action space
  - Provides a lower bound on expected performance
  
- **MomentumAgent**:
  - Uses a simple rule-based policy (e.g., accelerate in direction of current velocity)
  - Demonstrates how domain knowledge can be encoded into a policy

These baselines serve as:
1. Performance benchmarks for learning agents
2. Sanity checks for environment setup
3. Debugging tools when learning agents fail

## Model Building Utilities

For environments that use function approximation with neural networks, the codebase provides utilities for model creation and management.

```mermaid
graph TD
    subgraph "Model Factory"
        A["get_model"] --> B["Create neural network with configurable architecture"]
        B --> C["Linear model if no hidden layers"]
        B --> D["Multi-layer perceptron with hidden layers"]
    end
    
    subgraph "Model Analysis"
        E["count_parameters"] --> F["Count trainable parameters in model"]
        G["get_num_model_parameters"] --> F
    end
```

Sources: [04_lunar_lander/src/model_factory.py:7-42](), [04_lunar_lander/src/utils.py:60-62]()

Key model utilities:

- **Model Creation**:
  - `get_model`: Factory function that creates neural networks with configurable architectures
  - Supports both linear models and multi-layer perceptrons
  - Configurable hidden layer sizes

- **Model Analysis**:
  - `count_parameters`/`get_num_model_parameters`: Counts trainable parameters in a model
  - Useful for understanding model complexity

## Training and Evaluation Utilities

For more detailed information about training and evaluation utilities specific to each environment, see [Training and Evaluation Utilities](#6.1).

Sources: [02_mountain_car/src/loops.py:6-107](), [04_lunar_lander/src/evaluation.py:7-40]()

## Development Environment Setup

For information about setting up the development environment for all projects, see [Development Environment Setup](#6.2).

---

# Page: Training and Evaluation Utilities

# Training and Evaluation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/pyproject.toml](01_taxi/pyproject.toml)
- [01_taxi/src/loops.py](01_taxi/src/loops.py)
- [02_mountain_car/src/loops.py](02_mountain_car/src/loops.py)
- [02_mountain_car/src/momentum_agent.py](02_mountain_car/src/momentum_agent.py)
- [02_mountain_car/src/random_agent.py](02_mountain_car/src/random_agent.py)
- [02_mountain_car/src/sarsa_agent.py](02_mountain_car/src/sarsa_agent.py)
- [03_cart_pole/tensorboard_logs/.gitignore](03_cart_pole/tensorboard_logs/.gitignore)
- [03_cart_pole/tensorboard_logs/readme.md](03_cart_pole/tensorboard_logs/readme.md)

</details>



This document describes the shared utilities for training and evaluating reinforcement learning agents across different environments in the hands-on-rl repository. These utilities provide standardized loops for running experiments, collecting performance metrics, and analyzing agent performance consistently across various environments.

## Purpose and Scope

The training and evaluation utilities serve several critical purposes:

1. Providing a consistent interface for training agents across different environments
2. Standardizing how agents are evaluated for performance comparison
3. Collecting relevant metrics specific to each environment
4. Supporting experiment reproducibility through multi-run evaluations

These utilities are implemented separately in each environment but follow similar patterns and interfaces.

## System Architecture

### Training and Evaluation Loops

The following diagram illustrates the general structure and flow of the training and evaluation loops used across environments:

```mermaid
graph TD
    subgraph "Training Loop"
        train["train()"] --> |"initialize"| metrics1["Metrics Collection"]
        train --> |"for each episode"| episode1["Episode Loop"]
        episode1 --> |"reset"| env1["Environment.reset()"]
        episode1 --> |"while not done"| step1["Step Loop"]
        step1 --> |"get_action(state, epsilon)"| agent1["Agent"]
        step1 --> |"step(action)"| env2["Environment"]
        step1 --> |"update_parameters()"| agent2["Agent"]
        step1 --> |"track"| metrics2["Episode Metrics"]
        episode1 --> |"collect"| final1["Final Metrics"]
    end
    
    subgraph "Evaluation Loop"
        evaluate["evaluate()"] --> |"initialize"| metrics3["Metrics Collection"]
        evaluate --> |"for each episode"| episode2["Episode Loop"]
        episode2 --> |"reset"| env3["Environment.reset()"]
        episode2 --> |"while not done"| step2["Step Loop"]
        step2 --> |"get_action(state, epsilon)"| agent3["Agent"]
        step2 --> |"step(action)"| env4["Environment"]
        step2 --> |"track"| metrics4["Episode Metrics"]
        episode2 --> |"collect"| final2["Final Metrics"]
    end
```

Sources: [01_taxi/src/loops.py:9-118](), [02_mountain_car/src/loops.py:6-92]()

### Agent and Environment Interaction

The following diagram shows how the training utilities interface with agents and environments:

```mermaid
graph TD
    subgraph "Agent Interface"
        agent["BaseAgent"] --> |"implements"| getAction["get_action(state, epsilon)"]
        agent --> |"implements"| updateParams["update_parameters(state, action, reward, next_state, epsilon)"]
    end
    
    subgraph "Environment Interface"
        env["Gym Environment"] --> |"provides"| reset["reset()"]
        env --> |"provides"| step["step(action)"]
        env --> |"provides"| render["render()"]
    end
    
    subgraph "Training Utilities"
        train["train()"] --> |"uses"| agent
        train --> |"uses"| env
        train --> |"returns"| metrics1["Environment-specific Metrics"]
        
        evaluate["evaluate()"] --> |"uses"| agent
        evaluate --> |"uses"| env
        evaluate --> |"returns"| metrics2["Environment-specific Metrics"]
        
        trainMany["train_many_runs()"] --> |"calls multiple times"| train
        trainMany --> |"returns"| metrics3["Averaged Metrics"]
    end
```

Sources: [01_taxi/src/loops.py](), [02_mountain_car/src/loops.py](), [02_mountain_car/src/base_agent.py]()

## Key Functions and Usage

### Training Function

The `train` function exists in both the Taxi and Mountain Car environments with similar interfaces but environment-specific implementations:

```mermaid
classDiagram
    class train{
        +agent: BaseAgent
        +env: Gym Environment
        +n_episodes: int
        +epsilon: float or callable
        +returns: metrics tuple
    }
    
    class TaxiTrain{
        +returns: (agent, timesteps_per_episode, penalties_per_episode)
    }
    
    class MountainCarTrain{
        +returns: (reward_per_episode, max_position_per_episode)
    }
    
    train <|-- TaxiTrain
    train <|-- MountainCarTrain
```

Sources: [01_taxi/src/loops.py:9-54](), [02_mountain_car/src/loops.py:6-50]()

#### Implementation Differences

| Feature | Taxi Implementation | Mountain Car Implementation |
|---------|---------------------|------------------------------|
| Epsilon handling | Fixed value | Supports both fixed value and callable |
| Metrics tracked | Timesteps, penalties | Rewards, max position |
| Agent return | Returns updated agent | Does not return agent |
| Progress display | Uses tqdm | Uses tqdm with epsilon display |

Sources: [01_taxi/src/loops.py:9-54](), [02_mountain_car/src/loops.py:6-50]()

### Evaluation Function

The `evaluate` function tests a trained agent's performance:

```mermaid
classDiagram
    class evaluate{
        +agent: BaseAgent
        +env: Gym Environment
        +n_episodes: int
        +epsilon: float or callable
        +returns: metrics tuple
    }
    
    class TaxiEvaluate{
        +initial_state: int (optional)
        +returns: (timesteps_per_episode, penalties_per_episode, frames_per_episode)
    }
    
    class MountainCarEvaluate{
        +returns: (reward_per_episode, max_position_per_episode)
    }
    
    evaluate <|-- TaxiEvaluate
    evaluate <|-- MountainCarEvaluate
```

Sources: [01_taxi/src/loops.py:57-118](), [02_mountain_car/src/loops.py:53-92]()

### Multiple Training Runs

The Taxi environment also provides a `train_many_runs` function to run multiple training sessions and average the results:

```mermaid
graph TD
    trainMany["train_many_runs()"] --> |"for each run"| reset["agent.reset()"]
    reset --> |"call"| train["train()"]
    train --> |"store metrics"| storage["Metrics Storage"]
    storage --> |"average results"| final["Final Averaged Metrics"]
```

Sources: [01_taxi/src/loops.py:121-144]()

## Agent Interface Requirements

For an agent to work with these training and evaluation utilities, it must implement two key methods:

### Required Methods

```mermaid
classDiagram
    class BaseAgent{
        +get_action(state, epsilon) -> int
        +update_parameters(state, action, reward, next_state, epsilon) -> None
    }
    
    class RandomAgent{
        +get_action(state, epsilon) -> int
        +update_parameters(state, action, reward, next_state, epsilon) -> None
    }
    
    class SarsaAgent{
        +get_action(state, epsilon) -> int
        +update_parameters(state, action, reward, next_state, epsilon) -> None
    }
    
    class MomentumAgent{
        +get_action(state, epsilon) -> int
        +update_parameters(state, action, reward, next_state, epsilon) -> None
    }
    
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- SarsaAgent
    BaseAgent <|-- MomentumAgent
```

Sources: [02_mountain_car/src/random_agent.py](), [02_mountain_car/src/sarsa_agent.py](), [02_mountain_car/src/momentum_agent.py]()

### Method Details

1. **`get_action(state, epsilon)`**: Selects an action based on current state
   - Handles exploration-exploitation tradeoff using epsilon
   - Returns an integer representing the selected action

2. **`update_parameters(state, action, reward, next_state, epsilon)`**: Updates agent's internal parameters
   - In Taxi: [01_taxi/src/loops.py:37-43]()
   - In Mountain Car: [02_mountain_car/src/loops.py:39]()
   - Implementation varies by algorithm (Q-Learning, SARSA, etc.)

## Exploration Parameter (Epsilon)

Both implementations use an epsilon parameter to control exploration:

- In Taxi: epsilon is a fixed float value [01_taxi/src/loops.py:13]()
- In Mountain Car: epsilon can be either a float or a callable [02_mountain_car/src/loops.py:10-11]()

When epsilon is a callable, it allows for implementing decaying exploration strategies where the exploration rate changes over time:

```python
# Example of a callable epsilon
def decaying_epsilon(episode):
    return max(0.01, 1.0 - episode / 1000)  # Decay from 1.0 to 0.01

# Usage
reward_per_episode, max_position_per_episode = train(agent, env, n_episodes=1000, epsilon=decaying_epsilon)
```

Sources: [02_mountain_car/src/loops.py:25-28]()

## Environment-Specific Metrics

Different environments track metrics relevant to their specific tasks:

### Taxi Environment

- Timesteps per episode (efficiency)
- Penalties per episode (correctness)
- Frames per episode (visualization)

Sources: [01_taxi/src/loops.py:22-23](), [01_taxi/src/loops.py:72-74]()

### Mountain Car Environment

- Reward per episode (performance)
- Maximum position per episode (progress toward goal)

Sources: [02_mountain_car/src/loops.py:14-15](), [02_mountain_car/src/loops.py:61-62]()

## Usage Examples

### Basic Usage

```python
# Example from Taxi environment
import gym
from src.q_agent import QAgent

env = gym.make("Taxi-v3").env
agent = QAgent(env, alpha=0.1, gamma=0.6)

# Train the agent
agent, timesteps, penalties = train(agent, env, n_episodes=10000, epsilon=0.1)

# Evaluate the agent
eval_timesteps, eval_penalties, frames = evaluate(agent, env, n_episodes=100, epsilon=0.05)
```

Sources: [01_taxi/src/loops.py:146-164]()

### Multiple Training Runs

```python
# Train multiple times and average results
timesteps, penalties = train_many_runs(
    agent, env, n_episodes=1000, epsilon=0.1, n_runs=5
)
```

Sources: [01_taxi/src/loops.py:121-144]()

## Conclusion

The training and evaluation utilities provide a standardized framework for experimenting with reinforcement learning algorithms across different environments. These utilities ensure:

1. Consistent training and evaluation procedures
2. Environment-appropriate metric collection
3. Support for both exploration during training and exploitation during evaluation
4. Ability to average results across multiple runs for more reliable performance assessment

By using these utilities, researchers and students can focus on developing and understanding reinforcement learning algorithms rather than reimplementing training and evaluation boilerplate code for each environment.

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/README.md](01_taxi/README.md)
- [01_taxi/requirements.txt](01_taxi/requirements.txt)
- [03_cart_pole/poetry.lock](03_cart_pole/poetry.lock)
- [03_cart_pole/pyproject.toml](03_cart_pole/pyproject.toml)
- [04_lunar_lander/README.md](04_lunar_lander/README.md)
- [04_lunar_lander/requirements.txt](04_lunar_lander/requirements.txt)
- [04_lunar_lander/saved_agents/readme.md](04_lunar_lander/saved_agents/readme.md)
- [04_lunar_lander/tensorboard_logs/readme.md](04_lunar_lander/tensorboard_logs/readme.md)

</details>



This document provides comprehensive instructions for setting up the development environment across all projects in the hands-on-rl repository. It covers environment configuration, dependency management, and project-specific setup requirements to ensure a consistent and functional workspace for all reinforcement learning examples.

For information about common training and evaluation utilities, see [Training and Evaluation Utilities](#6.1).

## Repository Structure and Environment Files

The hands-on-rl repository contains multiple projects, each with its own environment configuration files:

```mermaid
graph TD
    subgraph "Repository Structure"
        ROOT["hands-on-rl/"] --> TAXI["01_taxi/"]
        ROOT --> MC["02_mountain_car/"]
        ROOT --> CP["03_cart_pole/"]
        ROOT --> LL["04_lunar_lander/"]
        
        TAXI --> TR["requirements.txt"]
        MC --> MCR["requirements.txt"]
        CP --> CPP["pyproject.toml"]
        CP --> CPL["poetry.lock"]
        LL --> LLR["requirements.txt"]
        
        TR --> TM["Run with pip"]
        MCR --> MCM["Run with pip"]
        CPP --> CPM["Run with Poetry"]
        LLR --> LLM["Run with pip"]
    end
```

Sources: [01_taxi/requirements.txt](), [03_cart_pole/pyproject.toml](), [03_cart_pole/poetry.lock](), [04_lunar_lander/requirements.txt]()

## Common Setup Process

All projects follow a similar setup process with slight variations in dependency management:

```mermaid
flowchart LR
    A["Prerequisites"] -->|"Python ≥ 3.7"| B["Clone Repository"]
    B -->|"git clone"| C["Virtual Environment"]
    C -->|"Create & Activate"| D["Install Dependencies"]
    D -->|"pip/poetry"| E["Set PYTHONPATH"]
    E -->|"export PYTHONPATH=."| F["Launch Jupyter"]
```

Sources: [01_taxi/README.md:28-71](), [04_lunar_lander/README.md:26-69]()

### Prerequisites

All projects require:
- Python 3.7 or newer
- Git for version control
- pip or Poetry (for Cart Pole) for package management

### Repository Setup

1. Clone the repository:
```bash
git clone https://github.com/Paulescu/hands-on-rl.git
cd hands-on-rl
```

2. Navigate to the specific project directory:
```bash
cd [project_directory]  # e.g., 01_taxi, 02_mountain_car
```

Sources: [01_taxi/README.md:32-36](), [04_lunar_lander/README.md:30-34]()

### Virtual Environment Setup

Create and activate a virtual environment to isolate project dependencies:

```bash
pip install virtualenv
virtualenv -p python3 venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

After activation, all commands should be run inside the virtual environment.

Sources: [01_taxi/README.md:38-49](), [04_lunar_lander/README.md:36-47]()

## Dependency Management

### Standard Projects (using pip)

For projects using standard pip requirements (01_taxi, 02_mountain_car, 04_lunar_lander):

```bash
pip install -r requirements.txt
export PYTHONPATH="."
```

Sources: [01_taxi/README.md:52-56](), [04_lunar_lander/README.md:50-54]()

### Cart Pole Project (using Poetry)

The Cart Pole project uses Poetry for dependency management:

```bash
# Install Poetry if not already installed (one-time)
# curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install
poetry shell
```

Sources: [03_cart_pole/pyproject.toml:7-31]()

## Dependency Ecosystem

The projects use a progressive set of dependencies that increase in complexity as you advance through the course:

```mermaid
graph TD
    subgraph "Dependency Architecture"
        BASE["Base Dependencies"] --> GYM["gym: Environments"]
        BASE --> NP["numpy: Computation"]
        BASE --> MPL["matplotlib: Visualization"]
        BASE --> JUP["jupyter: Notebooks"]
        
        DL["Deep Learning"] --> TORCH["torch: Neural Networks"]
        DL --> TB["tensorboard: Metrics Tracking"]
        
        EXP["Experiment Tools"] --> MLFLOW["mlflow: Experiment Tracking"]
        EXP --> OPTUNA["optuna: Hyperparameter Optimization"]
        
        SPEC["Special Requirements"] --> BOX2D["box2d-py: Physics for Lunar Lander"]
        SPEC --> NGROK["pyngrok: Colab Integration"]
    end
```

Sources: [01_taxi/requirements.txt:1-99](), [03_cart_pole/pyproject.toml:7-31](), [04_lunar_lander/requirements.txt:1-118]()

### Project-Specific Dependencies

#### Taxi Environment (01_taxi)
- Basic dependencies for tabular Q-learning:
  - gym==0.21.0
  - numpy==1.21.1
  - matplotlib==3.5.1
  - jupyter==1.0.0

#### Cart Pole Environment (03_cart_pole)
- Advanced dependencies for deep Q-learning:
  - Python 3.7.1-3.8
  - torch==1.10.1
  - tensorboard==2.7.0
  - mlflow==1.22.0
  - optuna==2.10.0
  - pyngrok==5.1.0

#### Lunar Lander Environment (04_lunar_lander)
- Dependencies for policy gradient methods:
  - torch==1.11.0
  - tensorboard==2.8.0
  - box2d-py==2.3.8
  - gym==0.17.2

Sources: [01_taxi/requirements.txt:1-99](), [03_cart_pole/pyproject.toml:7-31](), [04_lunar_lander/requirements.txt:1-118]()

## Launching Jupyter Notebooks

After setting up the environment, you can start Jupyter to run the notebooks:

```bash
jupyter notebook
# Or
jupyter lab
```

If you encounter launch issues, try:
```bash
jupyter notebook --NotebookApp.use_redirect_file=False
# Or
jupyter lab --NotebookApp.use_redirect_file=False
```

Sources: [01_taxi/README.md:58-71](), [04_lunar_lander/README.md:56-69]()

## Google Colab Integration for Cart Pole

The Cart Pole project includes integration with Google Colab for running hyperparameter optimization experiments:

```mermaid
flowchart TD
    subgraph "Colab Hyperparameter Optimization System"
        A["Google Colab Notebook"] --> B["Install Dependencies"]
        B --> C["Setup MLflow"]
        C --> D["Start Ngrok Tunnel"]
        D --> E["Run Optuna Search"]
        E -->|"Experiment Tracking"| F["Remote MLflow Server"]
        F -->|"Access via Ngrok URL"| G["MLflow UI"]
    end
```

Key components:
1. `pyngrok` for creating a tunnel to make MLflow UI accessible from Colab
2. `optuna` for structured hyperparameter search
3. `mlflow` for tracking experiments and visualizing results

Sources: [03_cart_pole/pyproject.toml:7-31]()

## Project Directories and Output Storage

Projects maintain organized directories for saved models and logs:

```mermaid
graph LR
    subgraph "Project Organization"
        LL["04_lunar_lander/"] --> SAVED["saved_agents/"]
        LL --> LOGS["tensorboard_logs/"]
        
        SAVED --> MODELS["Trained Policy Networks"]
        LOGS --> TB["TensorBoard Run Data"]
    end
```

Sources: [04_lunar_lander/saved_agents/readme.md](), [04_lunar_lander/tensorboard_logs/readme.md]()

## Common Issues and Troubleshooting

| Issue | Solution |
|-------|----------|
| Jupyter launch failure | Use `--NotebookApp.use_redirect_file=False` flag |
| Package version conflicts | Create a fresh virtual environment |
| PYTHONPATH errors | Ensure PYTHONPATH is set from the correct directory |
| PyTorch GPU compatibility | Check CUDA version compatibility if using GPU |
| MLflow connection issues | Verify Ngrok tunnel is active and URL is correct |

## Version Compatibility

The codebase has been tested with these version ranges:

| Component | Compatibility |
|-----------|---------------|
| Python | 3.7.1 - 3.8.x (Cart Pole restricted to 3.7.x) |
| PyTorch | 1.10.1 - 1.11.0 |
| Gym | 0.17.2 - 0.21.0 |
| TensorBoard | 2.7.0 - 2.8.0 |

Sources: [01_taxi/requirements.txt:1-99](), [03_cart_pole/pyproject.toml:7-31](), [04_lunar_lander/requirements.txt:1-118]()

## Summary

This development environment setup guide covers all necessary steps to prepare your system for running the hands-on reinforcement learning examples. Each project builds on the previous with increasing complexity in both algorithms and environment requirements. By following the project-specific setup instructions, you can create isolated environments with the appropriate dependencies to run all experiments successfully.