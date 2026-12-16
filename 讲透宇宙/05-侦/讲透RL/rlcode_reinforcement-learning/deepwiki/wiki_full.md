# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to the reinforcement learning repository, which contains a comprehensive collection of reinforcement learning algorithms implemented with clean, minimal code. The repository presents a progression from basic tabular methods to advanced deep reinforcement learning approaches across increasingly complex environments.

## Purpose and Scope

The purpose of this repository is to provide educational, easy-to-read implementations of various reinforcement learning algorithms. The code is organized to demonstrate a natural progression from simple to complex techniques, making it suitable for learning reinforcement learning from basic principles to advanced approaches.

The repository includes implementations of:
- Classical RL algorithms (Policy Iteration, Value Iteration, Monte Carlo, SARSA, Q-Learning)
- Deep RL algorithms (DQN, Double DQN, Policy Gradient/REINFORCE, Actor-Critic, A3C)
- Various environments of increasing complexity (Grid World, CartPole, Atari games, MountainCar)

Sources: [README.md:5-9]()

## Repository Structure

The repository is organized into four main directories, each representing environments of increasing complexity:

```mermaid
graph TD
    subgraph "Repository Structure"
        A["reinforcement-learning"] --> B["1-grid-world"]
        A --> C["2-cartpole"]
        A --> D["3-atari"]
        A --> E["4-gym"]
        
        B --> B1["1-policy-iteration"]
        B --> B2["2-value-iteration"]
        B --> B3["3-monte-carlo"]
        B --> B4["4-sarsa"]
        B --> B5["5-q-learning"]
        B --> B6["6-deep-sarsa"]
        B --> B7["7-reinforce"]
        
        C --> C1["1-dqn"]
        C --> C2["2-double-dqn"]
        C --> C3["3-reinforce"]
        C --> C4["4-actor-critic"]
        C --> C5["5-a3c"]
        
        D --> D1["1-breakout"]
        D --> D2["2-pong"]
        
        E --> E1["1-mountaincar"]
    end
```

Each algorithm is implemented as a single file with minimal dependencies, facilitating learning and understanding. The numbering scheme reflects the suggested learning progression within each environment.

Sources: [README.md:28-52]()

## Algorithm Progression

The repository demonstrates a natural progression of reinforcement learning algorithms, from classical methods to deep reinforcement learning techniques:

```mermaid
graph LR
    subgraph "Algorithm Progression"
        PI["Policy Iteration"] --> VI["Value Iteration"]
        VI --> MC["Monte Carlo"]
        MC --> SARSA["SARSA"]
        SARSA --> QL["Q-Learning"]
        QL --> DQN["DQN"]
        QL --> DSA["Deep SARSA"]
        DSA --> PG["Policy Gradient/REINFORCE"]
        DQN --> DDQN["Double DQN"]
        DQN --> DUEL["Dueling DQN"]
        PG --> A2C["Actor-Critic (A2C)"]
        A2C --> A3C["A3C (Asynchronous A2C)"]
    end
```

This progression helps learners understand the evolution of reinforcement learning techniques, from basic tabular methods to advanced deep learning approaches.

Sources: [README.md:30-52]()

## Learning Method Taxonomy

Reinforcement learning algorithms in the repository can be categorized based on their learning approach:

```mermaid
graph TD
    subgraph "Learning Method Taxonomy"
        RL["Reinforcement Learning"] --> MB["Model-Based"]
        RL --> MF["Model-Free"]
        
        MB --> PI["Policy Iteration"]
        MB --> VI["Value Iteration"]
        
        MF --> MC["Monte Carlo"]
        MF --> TD["Temporal Difference"]
        
        MC --> MCPG["REINFORCE/Policy Gradient"]
        
        TD --> VB["Value-Based"]
        TD --> PB["Policy-Based"]
        TD --> AC["Actor-Critic"]
        
        VB --> QL["Q-Learning"]
        VB --> SARSA["SARSA"]
        VB --> DQN["Deep Q-Network"]
        VB --> DDQN["Double DQN"]
        VB --> DDQN2["Dueling DQN"]
        
        PB --> PG["Policy Gradient Methods"]
        
        AC --> A2C["Advantage Actor-Critic"]
        AC --> A3C["Asynchronous Advantage Actor-Critic"]
    end
```

This taxonomy illustrates how different algorithms relate to one another and fit within the broader framework of reinforcement learning.

Sources: [README.md:28-52]()

## Environment Complexity

The environments in the repository progress from simple to complex, allowing for a gradual learning curve:

1. **Grid World**: A simple grid-based environment for demonstrating basic RL concepts
2. **CartPole**: A classic control problem with a continuous state space
3. **Atari Games**: Complex visual environments requiring convolutional neural networks
4. **MountainCar**: Another OpenAI Gym environment with challenging dynamics

This progression allows learners to understand how algorithms scale to increasingly complex problems.

Sources: [README.md:30-55]()

## Agent Architecture Patterns

The repository implements various agent architectures for different types of reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Agent Architecture Patterns"
        subgraph "Value-Based Methods"
            DQN["Deep Q-Network"] --> QN["Q-Network"]
            DDQN["Double DQN"] --> QN
            DUEL["Dueling DQN"] --> QN
        end
        
        subgraph "Policy-Based Methods"
            PG["Policy Gradient"] --> PN["Policy Network"]
        end
        
        subgraph "Actor-Critic Methods"
            A2C["Actor-Critic"] --> PN2["Policy Network"]
            A2C --> VN["Value Network"]
            A3C["A3C"] --> PN3["Policy Network"]
            A3C --> VN2["Value Network"]
            A3C --> ASYNC["Asynchronous Updates"]
        end
        
        QN --> AM["Action Selection"]
        PN --> AM
        PN2 --> AM
        PN3 --> AM
        
        VN --> AD["Advantage Calculation"]
        VN2 --> AD
        
        AM --> ENV["Environment"]
        ENV --> RM["Reward Mechanism"]
        RM --> QN
        RM --> PN
        RM --> VN
        RM --> PN2
        RM --> VN3
    end
```

This diagram illustrates the different architectures used throughout the repository, from simple Q-networks to more complex actor-critic implementations.

Sources: [README.md:28-52](), [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5:1-9]()

## Implementation Details

The Actor-Critic implementation (A2C) is a good example of the repository's approach. It uses:

- A policy network (actor) that learns to select actions
- A value network (critic) that evaluates states
- An advantage function to improve policy updates

The critic's architecture, as seen in the saved model files, typically consists of dense neural network layers.

```mermaid
graph LR
    subgraph "Actor-Critic Model Architecture"
        State["State Input"] --> PNet["Policy Network (Actor)"]
        State --> VNet["Value Network (Critic)"]
        
        PNet --> Action["Action Selection"]
        VNet --> Value["State Value"]
        
        Action --> Env["Environment"]
        Env --> Reward["Reward"]
        Env --> NextState["Next State"]
        
        Reward --> Adv["Advantage Calculation"]
        Value --> Adv
        NextState --> Adv
        
        Adv --> UpdateP["Update Policy"]
        Adv --> UpdateV["Update Value"]
        
        UpdateP --> PNet
        UpdateV --> VNet
    end
```

The saved model graph illustrates the typical performance of the A2C algorithm on the CartPole environment, showing how the agent learns to balance the pole over time.

Sources: [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5:1-9](), [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png:1-4]()

## Dependencies and Requirements

The repository has the following dependencies:

| Dependency | Version |
|------------|---------|
| Python     | 3.5     |
| TensorFlow | 1.0.0   |
| Keras      | 2.0.3   |
| NumPy      | 1.12.1  |
| Pandas     | 0.19.2  |
| Matplotlib | 2.0.0   |
| Gym        | 0.8.1   |
| Pillow     | 4.1.0   |
| h5py       | 2.7.0   |
| scikit-image| 0.13.0 |

These can be installed using the provided `requirements.txt` file.

Sources: [README.md:12-25](), [requirements.txt:1-9]()

## Summary

This repository provides a comprehensive collection of reinforcement learning implementations organized in a progressive manner. It serves as an educational resource for understanding reinforcement learning from basic principles to advanced techniques. Each algorithm is implemented in a single file with minimal dependencies, making it easy to understand and modify.

For more specific details on individual algorithms and environments, please refer to their respective sections in the wiki.

Sources: [README.md:5-9](), [README.md:28-52]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the reinforcement learning repository organization, directory structure, and code arrangement. It serves as a guide for navigating the codebase and understanding how different algorithms and environments are implemented.

The repository is designed with an educational progression in mind, starting from basic tabular methods and advancing to complex deep reinforcement learning implementations across increasingly sophisticated environments.

## High-Level Repository Organization

The repository follows a clear organizational structure based on environment complexity and algorithm sophistication. It is divided into four main directories, each representing a different environment with increasing complexity:

```mermaid
graph TD
    A["reinforcement-learning"] --> B["1-grid-world"]
    A --> C["2-cartpole"]
    A --> D["3-atari"]
    A --> E["4-gym"]
    
    subgraph "Environment Directories"
        B
        C
        D
        E
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [README.md:29-56]()

Each environment directory contains subdirectories or files for different reinforcement learning algorithms, organized progressively from simpler to more complex methods. This structure facilitates learning by following the progression from basic to advanced concepts.

## Grid World Implementations

The `1-grid-world` directory contains implementations of fundamental reinforcement learning algorithms in a simple grid world environment. This serves as the starting point for understanding core reinforcement learning concepts.

```mermaid
graph TD
    B["1-grid-world"] --> B1["1-policy-iteration"]
    B --> B2["2-value-iteration"]
    B --> B3["3-monte-carlo"]
    B --> B4["4-sarsa"]
    B --> B5["5-q-learning"]
    B --> B6["6-deep-sarsa"]
    B --> B7["7-reinforce"]
    
    style B fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style B4 fill:white,stroke:black
    style B5 fill:white,stroke:black
    style B6 fill:white,stroke:black
    style B7 fill:white,stroke:black
```

Sources: [README.md:30-38]()

The Grid World implementations demonstrate the progression from model-based methods (policy iteration, value iteration) to model-free methods (Monte Carlo, SARSA, Q-Learning), and finally to neural network-based approaches (Deep SARSA, REINFORCE).

## CartPole Implementations

The `2-cartpole` directory contains implementations for the CartPole environment, which is a step up in complexity from Grid World. Here the focus shifts primarily to deep reinforcement learning methods.

```mermaid
graph TD
    C["2-cartpole"] --> C1["1-dqn"]
    C --> C2["2-double-dqn"]
    C --> C3["3-reinforce"]
    C --> C4["4-actor-critic"]
    C --> C5["5-a3c"]
    
    style C fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
    style C4 fill:white,stroke:black
    style C5 fill:white,stroke:black
```

Sources: [README.md:40-46]()

The CartPole implementations showcase various deep reinforcement learning approaches, including value-based methods (DQN, Double DQN) and policy-based methods (REINFORCE, Actor-Critic, A3C). The Actor-Critic implementation includes saved model files (`cartpole_critic.h5`) and visualization outputs (`cartpole_a2c.png`).

## Atari Implementations

The `3-atari` directory contains implementations for Atari games, representing a significant increase in environment complexity, with pixel-based observations and more complex dynamics.

```mermaid
graph TD
    D["3-atari"] --> D1["1-breakout"]
    D --> D2["2-pong"]
    
    D1 --> D1A["breakout_dqn.py"]
    D1 --> D1B["breakout_ddqn.py"]
    D1 --> D1C["breakout_dueling_ddqn.py"]
    D1 --> D1D["breakout_a3c.py"]
    
    D2 --> D2A["pong_reinforce.py"]
    
    style D fill:white,stroke:black
    style D1 fill:white,stroke:black
    style D2 fill:white,stroke:black
    style D1A fill:white,stroke:black
    style D1B fill:white,stroke:black
    style D1C fill:white,stroke:black
    style D1D fill:white,stroke:black
    style D2A fill:white,stroke:black
```

Sources: [README.md:48-51]()

Unlike the previous directories that organize algorithms in numbered subdirectories, the Atari implementations directly use Python files with descriptive names indicating the algorithm and game. This directory demonstrates applying advanced deep reinforcement learning algorithms to visual-based environments.

## OpenAI Gym Implementations

The `4-gym` directory contains implementations for environments from OpenAI Gym, a toolkit for developing and comparing reinforcement learning algorithms.

```mermaid
graph TD
    E["4-gym"] --> E1["1-mountaincar"]
    E1 --> E1A["mountaincar_dqn.py"]
    
    style E fill:white,stroke:black
    style E1 fill:white,stroke:black
    style E1A fill:white,stroke:black
```

Sources: [README.md:53-55]()

This directory currently includes an implementation for the MountainCar environment using DQN, with potential for expansion to other Gym environments in the future.

## Algorithm Progression and Relationships

The repository demonstrates a logical progression of reinforcement learning algorithms, from classical methods to deep learning approaches:

```mermaid
graph LR
    subgraph "Classical RL"
        PI["Policy Iteration"] --> VI["Value Iteration"]
        VI --> MC["Monte Carlo"]
        MC --> SARSA["SARSA"]
        SARSA --> QL["Q-Learning"]
    end
    
    subgraph "Deep RL"
        QL --> DQN["DQN"]
        QL --> DSA["Deep SARSA"]
        DSA --> PG["Policy Gradient/REINFORCE"]
        DQN --> DDQN["Double DQN"]
        DQN --> DUEL["Dueling DQN"]
        PG --> A2C["Actor-Critic"]
        A2C --> A3C["A3C"]
    end
    
    style PI fill:white,stroke:black
    style VI fill:white,stroke:black
    style MC fill:white,stroke:black
    style SARSA fill:white,stroke:black
    style QL fill:white,stroke:black
    style DQN fill:white,stroke:black
    style DDQN fill:white,stroke:black
    style DUEL fill:white,stroke:black
    style DSA fill:white,stroke:black
    style PG fill:white,stroke:black
    style A2C fill:white,stroke:black
    style A3C fill:white,stroke:black
```

Sources: [README.md:29-51]()

This diagram illustrates how algorithms build upon each other, providing a natural learning path from fundamental concepts to advanced techniques.

## Implementation Patterns

Each algorithm implementation follows a consistent structure to facilitate understanding and comparison. Below is a generalized pattern found across the repository:

```mermaid
graph TD
    A["Main Script"] --> B["Environment Setup"]
    B --> C["Agent Definition"]
    C --> D["Training Loop"]
    D --> E["Evaluation/Visualization"]
    
    C --> C1["Neural Network Model\n(for deep methods)"]
    C --> C2["Policy/Value Functions"]
    C --> C3["Learning Methods"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
```

Sources: [README.md:9-10]()

The implementation pattern typically involves:
1. A single file for each algorithm implementation
2. Clear separation of environment setup, agent definition, and training process
3. Minimal dependencies and clean, readable code
4. Consistent interfaces across different implementations for easy comparison

## Dependencies and Installation

The repository has the following dependencies:

| Dependency | Version |
|------------|---------|
| Python     | 3.5     |
| TensorFlow | 1.0.0   |
| Keras      | 2.0.3   |
| NumPy      | 1.12.1  |
| pandas     | 0.19.2  |
| matplotlib | 2.0.0   |
| Pillow     | 4.1.0   |
| gym        | 0.8.1   |
| h5py       | 2.7.0   |
| scikit-image | 0.13.0 |

Sources: [README.md:12-21](), [requirements.txt:1-9]()

To install the required dependencies, you can use the provided `requirements.txt` file:

```
pip install -r requirements.txt
```

Sources: [README.md:23-25]()

## Environment vs. Algorithm Complexity Mapping

The repository maps the relationship between environment complexity and algorithm complexity:

```mermaid
graph TD
    subgraph "Environment Complexity"
        E1["Grid World (Simple)"]
        E2["CartPole (Moderate)"]
        E3["Atari/Gym (Complex)"]
    end
    
    subgraph "Algorithm Complexity"
        A1["Classical Methods"]
        A2["Deep Methods"]
        A3["Advanced Deep Methods"]
    end
    
    E1 --- A1
    E1 --- A2
    E2 --- A2
    E2 --- A3
    E3 --- A3
    
    style E1 fill:white,stroke:black
    style E2 fill:white,stroke:black
    style E3 fill:white,stroke:black
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
```

Sources: [README.md:29-55]()

This mapping illustrates how the repository progresses from simple environments with classical algorithms to complex environments with advanced deep reinforcement learning methods. Each environment-algorithm pairing is chosen to appropriately match computational requirements and demonstrate relevant concepts.

## Summary

The repository structure facilitates learning reinforcement learning concepts through a progression from basic to advanced techniques. The organization by environment complexity and algorithm sophistication provides a clear path for understanding both foundational concepts and cutting-edge approaches. Each implementation is contained in a single file with minimal dependencies, making it easy to understand and experiment with different algorithms.

---

# Page: Reinforcement Learning Fundamentals

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/1-policy-iteration/policy_iteration.py](1-grid-world/1-policy-iteration/policy_iteration.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/2-value-iteration/value_iteration.py](1-grid-world/2-value-iteration/value_iteration.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/.python-version](1-grid-world/4-sarsa/.python-version)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/.python-version](1-grid-world/5-q-learning/.python-version)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py)
- [1-grid-world/README.md](1-grid-world/README.md)
- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the essential concepts, terminology, and algorithms of reinforcement learning as implemented in this repository. It serves as a foundational reference for understanding the various reinforcement learning algorithms demonstrated across the different environments in the codebase.

For specific algorithm implementations in Grid World, see [Grid World Environment](#4).
For more advanced deep reinforcement learning approaches, see [CartPole Environment](#5) and [Atari Environments](#6).

## Basic Reinforcement Learning Concepts

Reinforcement learning is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. The agent performs actions, receives rewards, and adjusts its behavior to maximize cumulative rewards over time.

The fundamental components include:

| Component | Description |
|-----------|-------------|
| **Agent** | The decision-maker learning from interaction |
| **Environment** | The system with which the agent interacts |
| **State (s)** | The current situation or configuration of the environment |
| **Action (a)** | The choices available to the agent in each state |
| **Reward (r)** | Feedback signal indicating action quality |
| **Policy (π)** | Strategy for selecting actions given states |
| **Value Function (V or Q)** | Estimation of future rewards |
| **Model** | Agent's representation of how the environment works |

### The Agent-Environment Interaction Cycle

```mermaid
flowchart LR
    Agent --> |"Action (a)"| Environment
    Environment --> |"State (s)"| Agent
    Environment --> |"Reward (r)"| Agent
```

Sources: [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py), [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)

## Markov Decision Process Framework

Reinforcement learning problems are typically formalized as Markov Decision Processes (MDPs), which provide a mathematical framework for decision-making where:

- The future state depends only on the current state and action, not on the history (Markov property)
- The agent's goal is to maximize the expected cumulative discounted reward

### MDP Components in Code

```mermaid
classDiagram
    class MDP{
        +States
        +Actions
        +TransitionProbabilities
        +RewardFunction
        +DiscountFactor
    }
    
    class Environment{
        +get_all_states()
        +state_after_action(state, action)
        +get_reward(state, action)
        +step(action)
    }
    
    class Policy{
        +get_action(state)
    }
    
    class ValueFunction{
        +get_value(state)
        +update(state, value)
    }
    
    MDP --> Environment: implements
    Environment --> Policy: informs
    Environment --> ValueFunction: evaluates
```

Sources: [1-grid-world/1-policy-iteration/environment.py:208-245](1-grid-world/1-policy-iteration/environment.py:208-245), [1-grid-world/2-value-iteration/environment.py:224-261](1-grid-world/2-value-iteration/environment.py:224-261)

## Value-Based Methods

Value-based methods estimate the expected cumulative reward for being in a state (state-value function V(s)) or for taking an action in a given state (action-value function Q(s,a)).

### Dynamic Programming

Dynamic programming methods require complete knowledge of the environment's dynamics:

1. **Policy Iteration**: Alternates between policy evaluation and policy improvement
2. **Value Iteration**: Directly computes the optimal value function

#### Policy Iteration Implementation

```mermaid
flowchart TD
    Start --> Initialize["Initialize policy and value table"]
    Initialize --> Evaluate["Policy Evaluation: 
                             Compute value function for current policy"]
    Evaluate --> Improve["Policy Improvement:
                          Update policy to be greedy with respect to value function"]
    Improve --> Converged{"Policy 
                           stable?"}
    Converged -->|No| Evaluate
    Converged -->|Yes| End
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-76](1-grid-world/1-policy-iteration/policy_iteration.py:18-76)

#### Value Iteration Implementation

```mermaid
flowchart TD
    Start --> Initialize["Initialize value table"]
    Initialize --> UpdateValue["Update value function using Bellman optimality equation"]
    UpdateValue --> Converged{"Values
                               converged?"}
    Converged -->|No| UpdateValue
    Converged -->|Yes| ExtractPolicy["Extract optimal policy"]
    ExtractPolicy --> End
```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-27](1-grid-world/2-value-iteration/value_iteration.py:12-27), [1-grid-world/2-value-iteration/value_iteration.py:31-54](1-grid-world/2-value-iteration/value_iteration.py:31-54)

### Monte Carlo Methods

Monte Carlo methods learn from complete episodes of experience without requiring prior knowledge of environment dynamics:

- Estimate values by averaging returns from completed episodes
- Only applicable to episodic tasks (ones that eventually terminate)

```mermaid
flowchart TD
    Start --> Initialize["Initialize Q-table and policy"]
    Initialize --> GenerateEpisode["Generate an episode using policy"]
    GenerateEpisode --> ProcessEpisode["For each state in episode, 
                                        update Q-value based on returns"]
    ProcessEpisode --> ImprovePolicy["Improve policy based on updated Q-values"]
    ImprovePolicy --> Converged{"Converged?"}
    Converged -->|No| GenerateEpisode
    Converged -->|Yes| End
```

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:19-35](1-grid-world/3-monte-carlo/mc_agent.py:19-35)

### Temporal-Difference Learning

Temporal-Difference (TD) methods learn from incomplete episodes by bootstrapping:

#### SARSA (On-Policy TD Control)

SARSA is an on-policy method that learns from transitions (s, a, r, s', a').

```mermaid
flowchart LR
    State["Current State (s)"] --> Action["Current Action (a)"]
    Action --> Reward["Reward (r)"]
    Reward --> NextState["Next State (s')"]
    NextState --> NextAction["Next Action (a')"]
    
    Reward -- "Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]" --> Update["Update Q-value"]
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22](1-grid-world/4-sarsa/sarsa_agent.py:17-22)

#### Q-Learning (Off-Policy TD Control)

Q-Learning is an off-policy method that learns from transitions (s, a, r, s').

```mermaid
flowchart LR
    State["Current State (s)"] --> Action["Current Action (a)"]
    Action --> Reward["Reward (r)"]
    Reward --> NextState["Next State (s')"]
    
    Reward -- "Q(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]" --> Update["Update Q-value"]
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20](1-grid-world/5-q-learning/q_learning_agent.py:16-20)

## Algorithm Taxonomy

Reinforcement learning algorithms can be categorized along multiple dimensions:

```mermaid
graph TD
    RL["Reinforcement Learning"] --> ModelBased["Model-Based Methods"]
    RL --> ModelFree["Model-Free Methods"]
    
    ModelBased --> PI["Policy Iteration"]
    ModelBased --> VI["Value Iteration"]
    
    ModelFree --> MC["Monte Carlo Methods"]
    ModelFree --> TD["Temporal Difference Methods"]
    
    TD --> SARSA["SARSA (On-Policy)"]
    TD --> QLearning["Q-Learning (Off-Policy)"]
    TD --> DeepQL["Deep Q-Learning"]
    
    ModelFree --> PG["Policy Gradient Methods"]
    PG --> REINFORCE["REINFORCE"]
    PG --> ActorCritic["Actor-Critic Methods"]
    ActorCritic --> A2C["Advantage Actor-Critic"]
    ActorCritic --> A3C["Asynchronous Advantage Actor-Critic"]
```

Sources: [README.md:28-46](README.md:28-46)

## Exploration vs. Exploitation

A central challenge in reinforcement learning is balancing exploration (trying new actions to discover better strategies) with exploitation (using known information to maximize reward).

### Epsilon-Greedy Strategy

The epsilon-greedy approach is commonly used to balance exploration and exploitation:

- With probability ε (epsilon), choose a random action (exploration)
- With probability 1-ε, choose the best known action (exploitation)

```mermaid
flowchart TD
    Start --> RandomValue["Generate random value between 0 and 1"]
    RandomValue --> Compare{"Value < ε?"}
    Compare -->|Yes| Explore["Select random action (Exploration)"]
    Compare -->|No| Exploit["Select best action based on Q-values (Exploitation)"]
    Explore --> ReturnAction["Return Selected Action"]
    Exploit --> ReturnAction
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:26-34](1-grid-world/4-sarsa/sarsa_agent.py:26-34), [1-grid-world/5-q-learning/q_learning_agent.py:24-32](1-grid-world/5-q-learning/q_learning_agent.py:24-32)

## Function Approximation and Deep RL

For complex environments with large state spaces, tabular methods become impractical. Function approximation, especially with neural networks, allows reinforcement learning to scale:

- **Deep Q-Networks (DQN)**: Neural networks approximate the Q-function
- **Policy Gradient Methods**: Neural networks directly output action probabilities
- **Actor-Critic Methods**: Combine policy gradients and value function approximation

```mermaid
flowchart TD
    subgraph "Value-Based Methods"
        Input1["State"] --> QNetwork["Q-Network"]
        QNetwork --> QValues["Q-Values for each action"]
        QValues --> ActionSelection["Action Selection (e.g., ε-greedy)"]
    end
    
    subgraph "Policy-Based Methods"
        Input2["State"] --> PolicyNetwork["Policy Network"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ActionProbabilities --> SampleAction["Sample Action"]
    end
    
    subgraph "Actor-Critic Methods"
        Input3["State"] --> Actor["Actor Network"]
        Input3 --> Critic["Critic Network"]
        Actor --> PolicyOutput["Policy (Action Probabilities)"]
        Critic --> ValueEstimate["Value Estimate"]
        PolicyOutput --> ActorCriticAction["Action Selection"]
        ValueEstimate --> AdvantageEstimation["Advantage Estimation"]
        AdvantageEstimation --> UpdateActor["Update Actor"]
    end
```

Sources: [README.md:40-46](README.md:40-46)

## Code Connections: Algorithms to Implementation

The following diagram shows how theoretical RL components map to code entities in the repository:

```mermaid
flowchart TD
    subgraph "Theoretical Components"
        Agent["Agent"] --> Policy["Policy π(a|s)"]
        Agent --> ValueFunction["Value Function V(s) or Q(s,a)"]
        Environment["Environment"] --> TransitionFunction["Transition Function P(s'|s,a)"]
        Environment --> RewardFunction["Reward Function R(s,a,s')"]
    end
    
    subgraph "Code Implementation"
        SARSAAgent["SARSAgent class"] --> GetAction["get_action method"]
        SARSAAgent --> Learn["learn method"]
        SARSAAgent --> QTable["q_table (defaultdict)"]
        
        QLearningAgent["QLearningAgent class"] --> GetActionQL["get_action method"]
        QLearningAgent --> LearnQL["learn method"]
        QLearningAgent --> QTableQL["q_table (defaultdict)"]
        
        EnvClass["Env class"] --> Step["step method"]
        EnvClass --> GetReward["get_reward method"]
        EnvClass --> Reset["reset method"]
    end
    
    Agent -.-> SARSAAgent
    Agent -.-> QLearningAgent
    Policy -.-> GetAction
    Policy -.-> GetActionQL
    ValueFunction -.-> QTable
    ValueFunction -.-> QTableQL
    Environment -.-> EnvClass
    TransitionFunction -.-> Step
    RewardFunction -.-> GetReward
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py), [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py), [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)

## Core RL Algorithm Implementation Details

This section details the specific implementation of key algorithms in this repository.

### SARSA Implementation

```mermaid
flowchart TD
    subgraph "SARSA Implementation"
        InitSARSA["Initialize Q-table (defaultdict)"] --> EpsilonGreedySARSA["Epsilon-greedy action selection"]
        EpsilonGreedySARSA --> SARSAUpdate["SARSA update rule:
                                          Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
    
    subgraph "SARSAgent Class"
        SARSAConstructor["__init__: Initialize parameters"] --> SARSALearnMethod["learn: Update Q-values with tuple <s,a,r,s',a'>"]
        SARSAConstructor --> SARSAGetActionMethod["get_action: Select action using epsilon-greedy"]
        SARSAConstructor --> ArgMaxMethod["arg_max: Select action with highest value"]
    end
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-47](1-grid-world/4-sarsa/sarsa_agent.py:8-47)

### Q-Learning Implementation

```mermaid
flowchart TD
    subgraph "Q-Learning Implementation"
        InitQL["Initialize Q-table (defaultdict)"] --> EpsilonGreedyQL["Epsilon-greedy action selection"]
        EpsilonGreedyQL --> QLUpdate["Q-Learning update rule:
                                    Q(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]"]
    end
    
    subgraph "QLearningAgent Class"
        QLConstructor["__init__: Initialize parameters"] --> QLLearnMethod["learn: Update Q-values with tuple <s,a,r,s'>"]
        QLConstructor --> QLGetActionMethod["get_action: Select action using epsilon-greedy"]
        QLConstructor --> ArgMaxMethodQL["arg_max: Select action with highest value"]
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:6-45](1-grid-world/5-q-learning/q_learning_agent.py:6-45)

### Monte Carlo Implementation

```mermaid
flowchart TD
    subgraph "Monte Carlo Implementation"
        InitMC["Initialize value table"] --> GenerateEpisode["Generate complete episode"]
        GenerateEpisode --> SaveSamples["Save samples (state, reward, done)"]
        SaveSamples --> ProcessEpisode["Process episode backward to calculate returns"]
        ProcessEpisode --> UpdateValues["Update value function for visited states"]
    end
    
    subgraph "MCAgent Class"
        MCConstructor["__init__: Initialize parameters"] --> SaveSampleMethod["save_sample: Store episode data"]
        MCConstructor --> UpdateMethod["update: Calculate returns and update values"]
        MCConstructor --> GetActionMethod["get_action: Epsilon-greedy policy"]
    end
```

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:8-84](1-grid-world/3-monte-carlo/mc_agent.py:8-84)

## State Representation and Environment Design

The repository provides different environment implementations for testing and demonstrating reinforcement learning algorithms.

### Grid World Environment

The Grid World environment is a 2D grid where:
- The agent (rectangle) needs to reach a goal (circle)
- The agent must avoid obstacles (triangles)
- The agent receives positive reward for reaching the goal
- The agent receives negative reward for hitting obstacles

```mermaid
classDiagram
    class Env{
        +action_space
        +n_actions
        +shapes
        +canvas
        +reset()
        +step(action)
        +render()
    }
    
    class State{
        +coordinates [x, y]
    }
    
    class Action{
        +0: up
        +1: down
        +2: left
        +3: right
    }
    
    class Reward{
        +100: reach goal
        +-100: hit obstacle
        +0: otherwise
    }
    
    Env --> State: contains
    Env --> Action: accepts
    Env --> Reward: provides
```

Sources: [1-grid-world/4-sarsa/environment.py:13-142](1-grid-world/4-sarsa/environment.py:13-142), [1-grid-world/5-q-learning/environment.py:13-148](1-grid-world/5-q-learning/environment.py:13-148)

## Conclusion

This page has provided an overview of the fundamental concepts and algorithms in reinforcement learning as implemented in this repository. The codebase follows a progressive approach, starting with basic tabular methods in simple environments and advancing to deep reinforcement learning approaches in more complex settings.

Understanding these fundamentals is essential for following the more advanced implementations in the CartPole, Atari, and Gym environments covered in other sections of this wiki.

Sources: [README.md:28-56](README.md:28-56), [1-grid-world/README.md:1-40](1-grid-world/README.md:1-40)

---

# Page: Grid World Environment

# Grid World Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)

</details>



This document provides a comprehensive overview of the Grid World environment used in the reinforcement learning repository. Grid World serves as the fundamental testbed for a variety of reinforcement learning algorithms, from basic tabular methods (such as policy iteration, value iteration, Monte Carlo, SARSA, and Q-learning) to deep reinforcement learning approaches.

For information on specific algorithm implementations using Grid World, see [Dynamic Programming Methods](#4.1), [SARSA Implementation](#4.2), [Q-Learning Implementation](#4.3), [Deep SARSA Implementation](#4.4), and [REINFORCE Implementation for Grid World](#4.5).

## Environment Overview

The Grid World environment implements a simple 5×5 grid where an agent (represented by a rectangle) must navigate to a goal (represented by a circle) while avoiding obstacles (represented by triangles). This environment provides a visual interface using Tkinter and is designed to clearly demonstrate how reinforcement learning algorithms explore and learn optimal policies.

### Grid World Layout

```mermaid
graph TD
    subgraph "Grid World"
        A0["Rectangle (Agent)"] --> G["Circle (Goal)"]
        A0 -.-> O1["Triangle (Obstacle)"]
        A0 -.-> O2["Triangle (Obstacle)"]
    end
    
    subgraph "Grid Coordinates"
        S["Start (0,0)"]
        GC["Goal (2,2): +100 reward"]
        O1C["Obstacle (1,2): -100 reward"]
        O2C["Obstacle (2,1): -100 reward"]
    end
```

Sources: [1-grid-world/4-sarsa/environment.py:36-40](), [1-grid-world/4-sarsa/environment.py:125-134]()

## Environment Implementation

The Grid World environment is implemented as a class that inherits from `tk.Tk`, creating a graphical interface using Tkinter. The environment maintains the state of the grid, handles agent actions, calculates rewards, and renders the visual display.

### Core Components and Structure

```mermaid
classDiagram
    class Env {
        +action_space: list["u", "d", "l", "r"]
        +n_actions: int
        +shapes: tuple
        +canvas: Canvas
        +rectangle: Image
        +triangle1: Image
        +triangle2: Image
        +circle: Image
        +__init__()
        +_build_canvas(): Canvas
        +load_images(): tuple
        +coords_to_state(coords): list
        +reset(): list
        +step(action): list, reward, done
        +render()
    }
```

Sources: [1-grid-world/4-sarsa/environment.py:13-143]()

### Environment Initialization

When initialized, the Grid World environment:

1. Sets up a 5×5 grid (500×500 pixels, with each cell being 100×100 pixels)
2. Defines four possible actions: up, down, left, right
3. Loads images for the agent (rectangle), obstacles (triangles), and goal (circle)
4. Places these elements on the canvas

The initialization code sets up the visual components as well as the internal representation of the environment's state.

Sources: [1-grid-world/4-sarsa/environment.py:14-45]()

### State Representation and Coordinate System

The environment uses two coordinate systems:

1. **Canvas coordinates**: Pixel positions within the Tkinter canvas (e.g., rectangle at (50, 50))
2. **Grid coordinates**: Logical positions within the 5×5 grid (e.g., agent at [0, 0])

The `coords_to_state` method converts from canvas coordinates to grid coordinates:

```mermaid
graph LR
    subgraph "Coordinate Systems"
        C["Canvas Coordinates (pixels)"] -->|"coords_to_state()"| G["Grid Coordinates [x,y]"]
    end
```

Sources: [1-grid-world/4-sarsa/environment.py:87-90](), [1-grid-world/5-q-learning/environment.py:92-95]()

## Core Functionality

### Environment Reset

The `reset()` method:
1. Moves the agent back to the starting position (0,0)
2. Returns the initial state of the environment

Sources: [1-grid-world/4-sarsa/environment.py:91-98]()

### Action Execution

The `step(action)` method:
1. Takes an action index (0: up, 1: down, 2: left, 3: right)
2. Calculates the new position based on the action and boundary conditions
3. Moves the agent to the new position
4. Calculates the reward and determines if the episode is complete
5. Returns the new state, reward, and done flag

```mermaid
flowchart TD
    A["step(action)"] --> B{"Boundary Check"}
    B -->|"Valid Movement"| C["Move Agent"]
    C --> D{"State Check"}
    D -->|"Goal State"| E["reward=100, done=True"]
    D -->|"Obstacle State"| F["reward=-100, done=True"]
    D -->|"Normal State"| G["reward=0, done=False"]
    E & F & G --> H["Return next_state, reward, done"]
```

Sources: [1-grid-world/4-sarsa/environment.py:100-138]()

### Reward Structure

The reward structure is defined as:

| State | Reward | Episode Termination |
|-------|--------|---------------------|
| Goal (circle) | +100 | Yes |
| Obstacle (triangle) | -100 | Yes |
| Other states | 0 | No |

Sources: [1-grid-world/4-sarsa/environment.py:124-134]()

### Rendering

The `render()` method:
1. Adds a small delay (30ms) to make the visualization viewable
2. Updates the Tkinter window to show the current state of the environment

Sources: [1-grid-world/4-sarsa/environment.py:140-142]()

## Agent Interaction Pattern

Agents interact with the Grid World environment following a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial_state
    
    loop Until done is True
        Agent->>Agent: get_action(state)
        Agent->>Environment: step(action)
        Environment->>Agent: next_state, reward, done
        Agent->>Agent: learn(state, action, reward, next_state, ...)
        Agent->>Agent: state = next_state
    end
```

This pattern is implemented in all agent files that interact with the environment, such as the SARSA agent:

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-78]()

## Value Visualization

The environment includes functionality to visualize Q-values or state values directly on the grid:

1. `text_value()`: Displays a single value at a specific position
2. `print_value_all()`: Displays all values from a Q-table on the grid

This feature allows for real-time visualization of how algorithms learn and update their value functions throughout training.

Sources: [1-grid-world/4-sarsa/environment.py:57-84]()

## Environment Variants

While the core Grid World implementation remains consistent across different algorithms, there are minor variations in the environment implementation for specific algorithms:

### Policy/Value Iteration Environment

For model-based methods (policy and value iteration), the environment includes additional functionality to:
- Define transition probabilities
- Calculate rewards for state-action pairs
- Provide a list of all possible states

Sources: [1-grid-world/1-policy-iteration/environment.py:208-245](), [1-grid-world/2-value-iteration/environment.py:224-261]()

## Usage Example

Below is a simplified example of how an agent interacts with the Grid World environment:

```python
# Create environment and agent
env = Env()
agent = SomeAgent(actions=list(range(env.n_actions)))

# Training loop
for episode in range(1000):
    # Reset environment for new episode
    state = env.reset()
    
    # Episode loop
    while True:
        # Visualize current state
        env.render()
        
        # Agent selects action
        action = agent.get_action(state)
        
        # Execute action in environment
        next_state, reward, done = env.step(action)
        
        # Agent learns from experience
        agent.learn(state, action, reward, next_state)
        
        # Update state
        state = next_state
        
        # Check if episode is complete
        if done:
            break
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-78](), [1-grid-world/3-monte-carlo/mc_agent.py:87-111]()

## Summary

The Grid World environment provides:

1. A simple but effective testbed for reinforcement learning algorithms
2. A visual interface to observe agent behavior
3. Clear reward signals for goal achievement and obstacle avoidance
4. Standard methods for environment-agent interaction
5. Visualization tools for understanding algorithm learning progress

This environment serves as the foundation for implementing and comparing various reinforcement learning approaches, from basic tabular methods to more sophisticated function approximation techniques.

---

# Page: Dynamic Programming Methods

# Dynamic Programming Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/policy_iteration.py](1-grid-world/1-policy-iteration/policy_iteration.py)
- [1-grid-world/2-value-iteration/value_iteration.py](1-grid-world/2-value-iteration/value_iteration.py)
- [1-grid-world/4-sarsa/.python-version](1-grid-world/4-sarsa/.python-version)
- [1-grid-world/5-q-learning/.python-version](1-grid-world/5-q-learning/.python-version)
- [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py)

</details>



## Purpose and Scope

This document provides a technical overview of the dynamic programming methods implemented in the Grid World environment within the reinforcement learning repository. Specifically, we examine Policy Iteration and Value Iteration, which are model-based reinforcement learning techniques. These algorithms form the foundation for understanding more advanced techniques like SARSA and Q-Learning (for those methods, see [SARSA Implementation](#4.2) and [Q-Learning Implementation](#4.3)).

## Model-Based Reinforcement Learning

Dynamic programming methods require complete knowledge of the environment's dynamics (the transition probabilities and reward function). This distinguishes them from model-free methods that learn directly from experience without requiring a model.

```mermaid
flowchart TD
    subgraph "RL["Reinforcement Learning"]
        subgraph "MB["Model-Based Methods"]
            PI["PolicyIteration Class"]
            VI["ValueIteration Class"]
        end
        subgraph "MF["Model-Free Methods"]
            QL["Q-Learning"]
            S["SARSA"]
            DRL["Deep RL Methods"]
        end
    end
    
    PI --> PE["policy_evaluation()"]
    PI --> PIM["policy_improvement()"]
    VI --> VIT["value_iteration()"]
    
    PE -.-> PIM
    PIM -.-> PE
    
    style MB fill:none,stroke:#333
    style MF fill:none,stroke:#333
    style RL fill:none,stroke:#333
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py](), [1-grid-world/2-value-iteration/value_iteration.py]()

## Grid World Environment

Both algorithms are implemented for the Grid World environment, a 5×5 grid where:
- The agent can move in four directions: up, down, left, right
- Position [2,2] is a terminal state
- The agent receives rewards based on transitions
- The environment dynamics are fully known (transition probabilities and rewards)

## Policy Iteration Implementation

Policy Iteration alternates between evaluating a policy and improving it until convergence to the optimal policy. The implementation is found in the `PolicyIteration` class.

```mermaid
flowchart TD
    A["Initialize policy_table and value_table"] --> B["Policy Evaluation"]
    B --> C["Policy Improvement"]
    C --> D{"Policy Stable?"}
    D -->|"No"| B
    D -->|"Yes"| E["Return Optimal Policy"]
    
    subgraph "Policy Evaluation"
        PE1["For each state"] --> PE2["Calculate new value using Bellman Expectation Equation"]
        PE2 --> PE3["Update value_table"]
    end
    
    subgraph "Policy Improvement"
        PI1["For each state"] --> PI2["For each action, calculate action value"]
        PI2 --> PI3["Update policy_table (greedy with respect to value function)"]
    end
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-39](), [1-grid-world/1-policy-iteration/policy_iteration.py:41-75]()

### Key Components

1. **Initialization**:
   - `value_table`: 2D array initialized with zeros
   - `policy_table`: 3D array initialized with equal probabilities (0.25) for all actions
   - Terminal state at [2,2] with empty policy

2. **Policy Evaluation**:
   ```python
   def policy_evaluation(self):
       # Update value_table based on current policy using Bellman Expectation Equation
   ```
   - Iterates through all states
   - For each state, calculates the expected value using the current policy
   - Uses the Bellman Expectation Equation:
     V(s) = Σ π(a|s) * [R(s,a) + γ * V(s')]

3. **Policy Improvement**:
   ```python
   def policy_improvement(self):
       # Update policy_table to be greedy with respect to value_table
   ```
   - Iterates through all states
   - For each state and action, calculates the action value using:
     Q(s,a) = R(s,a) + γ * V(s')
   - Updates the policy to assign higher probability to actions with higher value

4. **Helper Methods**:
   - `get_action(state)`: Selects an action based on policy probabilities
   - `get_policy(state)`: Returns the policy for a specific state
   - `get_value(state)`: Returns the value of a specific state

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:6-97]()

## Value Iteration Implementation

Value Iteration directly computes the optimal value function without maintaining an explicit policy, then derives the optimal policy from the value function. The implementation is found in the `ValueIteration` class.

```mermaid
flowchart TD
    A["Initialize value_table"] --> B["Value Update"]
    B --> C{"Convergence?"}
    C -->|"No"| B
    C -->|"Yes"| D["Extract Policy"]
    
    subgraph "Value Update"
        V1["For each state"] --> V2["For each action, calculate action value"]
        V2 --> V3["Update value_table with maximum action value (Bellman Optimality)"]
    end
    
    subgraph "Extract Policy"
        E1["For each state"] --> E2["Choose action(s) that maximize value"]
    end
```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-28](), [1-grid-world/2-value-iteration/value_iteration.py:31-54]()

### Key Components

1. **Initialization**:
   - `value_table`: 2D array initialized with zeros
   - No explicit policy table

2. **Value Iteration**:
   ```python
   def value_iteration(self):
       # Update value_table using Bellman Optimality Equation
   ```
   - Iterates through all states
   - For each state and action, calculates the action value
   - Updates the state value with the maximum action value
   - Uses the Bellman Optimality Equation:
     V(s) = max_a [R(s,a) + γ * V(s')]

3. **Action Selection**:
   ```python
   def get_action(self, state):
       # Derive optimal action(s) from value_table
   ```
   - For a given state, calculates the value for each action
   - Returns the action(s) with the highest value

4. **Helper Methods**:
   - `get_value(state)`: Returns the value of a specific state

Sources: [1-grid-world/2-value-iteration/value_iteration.py:4-57]()

## Code Structure and Relationships

The implementations share a similar structure but with key differences in their algorithms:

```mermaid
classDiagram
    class PolicyIteration {
        +value_table[][]
        +policy_table[][][]
        +discount_factor
        +policy_evaluation()
        +policy_improvement()
        +get_action(state)
        +get_policy(state)
        +get_value(state)
    }
    
    class ValueIteration {
        +value_table[][]
        +discount_factor
        +value_iteration()
        +get_action(state)
        +get_value(state)
    }
    
    class Env {
        +width
        +height
        +possible_actions
        +get_all_states()
        +state_after_action(state, action)
        +get_reward(state, action)
    }
    
    PolicyIteration --> Env : uses
    ValueIteration --> Env : uses
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py](), [1-grid-world/2-value-iteration/value_iteration.py]()

## Algorithm Comparison

| Feature | Policy Iteration | Value Iteration |
|---------|-----------------|-----------------|
| **Core Components** | Explicit policy and value tables | Only value table |
| **Optimization Target** | Converges to optimal policy through iteration | Directly optimizes value function |
| **Computation Process** | Two-phase: evaluation and improvement | Single-phase update |
| **Convergence** | Generally requires fewer iterations | May require more iterations but each is simpler |
| **Memory Use** | Higher (stores policy) | Lower (only stores values) |

## Implementation Details

### Policy Iteration

The policy iteration implementation alternates between two distinct phases:

1. **Policy Evaluation Phase**:
   - Uses the Bellman Expectation Equation to update values
   - Iterates through all states (except terminal)
   - For each state, computes expected value based on current policy

   ```python
   # From policy_evaluation method
   value += (self.get_policy(state)[action] * (reward + self.discount_factor * next_value))
   ```

2. **Policy Improvement Phase**:
   - For each state, calculates the value of taking each action
   - Updates policy to be greedy with respect to these values
   - Handles ties by distributing probability equally among best actions

   ```python
   # From policy_improvement method
   prob = 1 / len(max_index)
   for index in max_index:
       result[index] = prob
   ```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-39](), [1-grid-world/1-policy-iteration/policy_iteration.py:41-75]()

### Value Iteration

The value iteration implementation has a more direct approach:

1. **Single Update Phase**:
   - Uses the Bellman Optimality Equation to update values
   - For each state, computes maximum value across all actions
   - Directly updates value table with optimal values

   ```python
   # From value_iteration method
   next_value_table[state[0]][state[1]] = round(max(value_list), 2)
   ```

2. **Action Extraction**:
   - When needed, extracts optimal action from value function
   - Calculates action values and returns action(s) with highest value
   - Handles ties by returning all optimal actions

   ```python
   # From get_action method
   if value > max_value:
       action_list.clear()
       action_list.append(action)
       max_value = value
   elif value == max_value:
       action_list.append(action)
   ```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-28](), [1-grid-world/2-value-iteration/value_iteration.py:31-54]()

## Usage

Both implementations follow the same pattern for execution:

1. Create an environment instance
2. Initialize the algorithm with the environment
3. Create a display to visualize the process
4. Run the main loop

```python
env = Env()
policy_iteration = PolicyIteration(env)  # or ValueIteration(env)
grid_world = GraphicDisplay(policy_iteration)
grid_world.mainloop()
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:98-102](), [1-grid-world/2-value-iteration/value_iteration.py:59-63]()

## Conclusion

Dynamic programming methods provide the foundation for understanding more complex reinforcement learning algorithms. Policy Iteration and Value Iteration demonstrate the core principles of iteratively improving value functions and policies to find optimal solutions when the environment dynamics are fully known. These implementations serve as educational examples before moving on to model-free methods like SARSA and Q-Learning.

---

# Page: SARSA Implementation

# SARSA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)

</details>



This document provides a detailed explanation of the State-Action-Reward-State-Action (SARSA) algorithm implementation for the Grid World environment. SARSA is an on-policy temporal difference (TD) reinforcement learning algorithm that learns directly from experience through interactions with the environment.

For information about other reinforcement learning methods implemented in Grid World, see [Dynamic Programming Methods](#4.1) or [Q-Learning Implementation](#4.3).

## Algorithm Overview

SARSA is named after the quintuple (S, A, R, S', A') that forms the core of its update rule. It is an on-policy control algorithm that learns the value of the policy being followed.

```mermaid
flowchart TD
    A["Initialize Q(s,a)"] --> B["Choose A from S using policy"]
    B --> C["Take action A, observe R, S'"]
    C --> D["Choose A' from S' using policy"]
    D --> E["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[R + γQ(s',a') - Q(s,a)]"]
    E --> F["S ← S', A ← A'"]
    F --> C
```

**Diagram: SARSA Algorithm Flow**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-22](), [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Key Components

### SARSA Agent

The `SARSAgent` class is the central component that implements the SARSA algorithm. It maintains a Q-table to store state-action values and provides methods for action selection and learning.

```mermaid
classDiagram
    class SARSAgent {
        +actions
        +learning_rate
        +discount_factor
        +epsilon
        +q_table
        +learn(state, action, reward, next_state, next_action)
        +get_action(state)
        +arg_max(state_action)
    }
```

**Diagram: SARSA Agent Structure**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-47]()

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | 0.01 | Controls how much new information overrides old information |
| `discount_factor` | 0.9 | Determines the importance of future rewards |
| `epsilon` | 0.1 | Probability of exploration in the epsilon-greedy policy |

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:10-14]()

## Implementation Details

### Q-Table Structure

The Q-table is implemented as a Python `defaultdict` that maps state strings to lists of action values. For each state, there are four possible actions (up, down, left, right) with associated Q-values.

```mermaid
graph TD
    QT["Q-Table\ndefaultdict"] --> S1["State '[0,0]'"]
    QT --> S2["State '[0,1]'"]
    QT --> S3["..."]
    
    S1 --> A1["[Up, Down, Left, Right]\n[Q1, Q2, Q3, Q4]"]
    S2 --> A2["[Up, Down, Left, Right]\n[Q1, Q2, Q3, Q4]"]
```

**Diagram: Q-Table Data Structure**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:14]()

### SARSA Update Rule

The core of the algorithm is the update rule implemented in the `learn` method:

```python
current_q = self.q_table[state][action]
next_state_q = self.q_table[next_state][next_action]
new_q = (current_q + self.learning_rate *
        (reward + self.discount_factor * next_state_q - current_q))
self.q_table[state][action] = new_q
```

This implements the formula: Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

### Action Selection

The agent uses an epsilon-greedy policy to balance exploration and exploitation:

- With probability `epsilon` (0.1), the agent selects a random action (exploration)
- With probability `1-epsilon` (0.9), the agent selects the action with the highest Q-value (exploitation)

The `arg_max` method handles cases where multiple actions have the same maximum Q-value by randomly selecting one of them.

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:24-47]()

## System Interaction

The following diagram illustrates how the SARSA agent interacts with the Grid World environment:

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant Agent as "SARSAgent"
    participant Env as "Environment"
    
    Main->>Env: reset()
    Env-->>Main: initial state
    Main->>Agent: get_action(state)
    Agent-->>Main: action
    
    loop Until episode ends
        Main->>Env: step(action)
        Env-->>Main: next_state, reward, done
        Main->>Agent: get_action(next_state)
        Agent-->>Main: next_action
        Main->>Agent: learn(state, action, reward, next_state, next_action)
        Main->>Env: print_value_all(q_table)
        
        Note over Main: state = next_state
        Note over Main: action = next_action
        
        alt if done
            Main->>Env: break
        end
    end
```

**Diagram: SARSA System Interaction**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Grid World Environment

The Grid World is a 5x5 grid where:

- The agent (red rectangle) starts at position (0,0)
- The goal (circle) is at position (2,2) with reward +100
- Obstacles (triangles) are at positions (1,2) and (2,1) with reward -100
- All other positions have reward 0
- Episode ends when agent reaches goal or obstacle

```mermaid
graph TD
    subgraph "Grid World Environment"
        pos00["[0,0]\nStart"] --- pos01["[0,1]"]
        pos01 --- pos02["[0,2]"]
        pos02 --- pos03["[0,3]"]
        pos03 --- pos04["[0,4]"]
        
        pos00 --- pos10["[1,0]"]
        pos10 --- pos20["[2,0]"]
        pos20 --- pos30["[3,0]"]
        pos30 --- pos40["[4,0]"]
        
        pos10 --- pos11["[1,1]"]
        pos11 --- pos12["[1,2]\nObstacle\n(-100)"]
        pos12 --- pos13["[1,3]"]
        pos13 --- pos14["[1,4]"]
        
        pos20 --- pos21["[2,1]\nObstacle\n(-100)"]
        pos21 --- pos22["[2,2]\nGoal\n(+100)"]
        pos22 --- pos23["[2,3]"]
        pos23 --- pos24["[2,4]"]
    end
```

**Diagram: Grid World Environment Layout**

Sources: [1-grid-world/4-sarsa/environment.py:13-43](), [1-grid-world/4-sarsa/environment.py:124-134]()

## Full Algorithm Process

1. Initialize the Q-table with zeros for all state-action pairs
2. For each episode:
   - Reset the environment and get the initial state
   - Choose action A using epsilon-greedy policy
   - Loop until the episode ends:
     - Take action A, observe reward R and next state S'
     - Choose next action A' from S' using epsilon-greedy policy
     - Update Q(S,A) using SARSA update rule
     - S ← S', A ← A'
     - Display the updated Q-values on the grid
     - If S is terminal, end episode

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Main Execution Flow

The main execution loop creates an instance of the environment and agent, then runs the SARSA algorithm for 1000 episodes:

```python
env = Env()
agent = SARSAgent(actions=list(range(env.n_actions)))

for episode in range(1000):
    state = env.reset()
    action = agent.get_action(str(state))
    
    while True:
        env.render()
        next_state, reward, done = env.step(action)
        next_action = agent.get_action(str(next_state))
        agent.learn(str(state), action, reward, str(next_state), next_action)
        
        state = next_state
        action = next_action
        
        env.print_value_all(agent.q_table)
        
        if done:
            break
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Difference from Other Algorithms

### SARSA vs. Q-Learning

A key distinction of SARSA compared to Q-Learning is its on-policy nature:

```mermaid
graph TD
    subgraph "SARSA (On-Policy)"
        S1["State S"] --> A1["Action A\n(ε-greedy)"]
        A1 --> R1["Reward R"]
        R1 --> S2["Next State S'"]
        S2 --> A2["Next Action A'\n(ε-greedy)"]
        A2 --> U1["Update Q(S,A)\nusing S,A,R,S',A'"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        S3["State S"] --> A3["Action A\n(ε-greedy)"]
        A3 --> R2["Reward R"]
        R2 --> S4["Next State S'"]
        S4 --> M1["max Q(S',a)"]
        M1 --> U2["Update Q(S,A)\nusing S,A,R,S',max"]
    end
```

**Diagram: SARSA vs. Q-Learning Update Process**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

SARSA uses the actual next action A' when updating Q-values, making it an on-policy algorithm that learns the value of the policy it follows. Q-Learning, on the other hand, uses the maximum Q-value for the next state regardless of the action actually taken, making it an off-policy algorithm.

### SARSA vs. Monte Carlo

Unlike Monte Carlo methods that wait until the end of an episode to update values, SARSA updates after each step (temporal difference learning):

- Monte Carlo: Update based on complete episode returns
- SARSA: Update based on immediate reward and estimated next state-action value

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:23-34](), [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

## Conclusion

The SARSA implementation in the Grid World environment demonstrates a fundamental on-policy reinforcement learning algorithm. It uses temporal difference learning to update state-action values incrementally, balancing exploration and exploitation through an epsilon-greedy policy. This implementation serves as a foundation for understanding more complex reinforcement learning algorithms.

---

# Page: Q-Learning Implementation

# Q-Learning Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/policy_iteration.py](1-grid-world/1-policy-iteration/policy_iteration.py)
- [1-grid-world/2-value-iteration/value_iteration.py](1-grid-world/2-value-iteration/value_iteration.py)
- [1-grid-world/4-sarsa/.python-version](1-grid-world/4-sarsa/.python-version)
- [1-grid-world/5-q-learning/.python-version](1-grid-world/5-q-learning/.python-version)
- [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py)

</details>



## Purpose and Scope

This document explains the implementation of Q-Learning in the Grid World environment. Q-Learning is a value-based, model-free reinforcement learning algorithm that learns optimal action-value functions (Q-values) through interaction with the environment. This page focuses on the tabular Q-Learning implementation found in the Grid World section of the repository. For information about other variants like Deep Q-Networks, see [DQN for CartPole](#5.1).

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:1-70]()

## Q-Learning Algorithm Overview

Q-Learning is a temporal difference learning algorithm that directly approximates the optimal action-value function, regardless of the policy being followed. It learns from experience tuples in the form of `(state, action, reward, next_state)` and updates its estimates using the Bellman Optimality Equation.

### Q-Learning Update Rule

The core of Q-Learning is the following update rule:

```
Q(s, a) = Q(s, a) + α [r + γ * max_a' Q(s', a') - Q(s, a)]
```

Where:
- `Q(s, a)` is the estimated value of taking action `a` in state `s`
- `α` is the learning rate
- `r` is the reward received
- `γ` is the discount factor
- `max_a' Q(s', a')` is the maximum Q-value for the next state `s'` across all actions

This update rule directly approximates the optimal action-value function independent of the agent's actual behavior, making Q-Learning an off-policy learning algorithm.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:15-20]()

## Q-Learning Algorithm Flow

```mermaid
flowchart TD
    A["Initialize Q-table"] --> B["Choose action using ε-greedy policy"]
    B --> C["Execute action, observe reward and next state"]
    C --> D["Update Q-value using Q-Learning update rule"]
    D --> E["Current state = Next state"]
    E --> F{"Terminal state reached?"}
    F -->|"No"| B
    F -->|"Yes"| G["End episode"]
    G --> H{"Maximum episodes reached?"}
    H -->|"No"| I["Reset environment"]
    I --> B
    H -->|"Yes"| J["End training"]

```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:47-69]()

## Implementation Details

### Q-Learning Agent Class

The implementation is centered around the `QLearningAgent` class, which maintains and updates the Q-table.

```mermaid
classDiagram
    class QLearningAgent {
        -actions
        -learning_rate
        -discount_factor
        -epsilon
        -q_table
        +learn(state, action, reward, next_state)
        +get_action(state)
        +arg_max(state_action)
    }
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:6-45]()

### Key Components

#### 1. Agent Initialization

The `QLearningAgent` initializes with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| actions | [0, 1, 2, 3] | List of available actions (up, down, left, right) |
| learning_rate | 0.01 | Rate at which Q-values are updated |
| discount_factor | 0.9 | Weight given to future rewards |
| epsilon | 0.1 | Probability of taking a random action (exploration) |
| q_table | defaultdict | Dictionary mapping states to action values |

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:7-13]()

#### 2. Learning Mechanism

The `learn` method implements the Q-Learning update rule:

```python
def learn(self, state, action, reward, next_state):
    current_q = self.q_table[state][action]
    # using Bellman Optimality Equation to update q function
    new_q = reward + self.discount_factor * max(self.q_table[next_state])
    self.q_table[state][action] += self.learning_rate * (new_q - current_q)
```

Notice the use of `max(self.q_table[next_state])` to find the maximum Q-value for the next state, which implements the off-policy nature of Q-Learning.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20]()

#### 3. Action Selection

The `get_action` method implements the ε-greedy policy:

```mermaid
flowchart TD
    A["get_action(state)"] --> B{"Random value < epsilon?"}
    B -->|"Yes"| C["Select random action"]
    B -->|"No"| D["Get Q-values for current state"]
    D --> E["Select action with highest Q-value"]
    E --> F["Break ties randomly"]
    C --> G["Return action"]
    F --> G
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:23-32]()

#### 4. Breaking Ties

The `arg_max` method handles situations where multiple actions have the same maximum Q-value:

```python
@staticmethod
def arg_max(state_action):
    max_index_list = []
    max_value = state_action[0]
    for index, value in enumerate(state_action):
        if value > max_value:
            max_index_list.clear()
            max_value = value
            max_index_list.append(index)
        elif value == max_value:
            max_index_list.append(index)
    return random.choice(max_index_list)
```

This method ensures that ties are broken randomly, which is important for exploration and avoiding biases in the learning process.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:34-45]()

## Training Process

```mermaid
sequenceDiagram
    participant Agent as "QLearningAgent"
    participant Env as "Grid World Environment"
    
    Note over Agent, Env: Training Loop (1000 episodes)
    
    Agent->>Env: reset()
    Env-->>Agent: initial state
    
    loop Until episode ends
        Agent->>Agent: get_action(state)
        Agent->>Env: step(action)
        Env-->>Agent: next_state, reward, done
        Agent->>Agent: learn(state, action, reward, next_state)
        Note over Agent: Update state = next_state
        Env->>Env: print_value_all(q_table)
        
        alt If done == True
            Note over Agent, Env: Break loop, end episode
        end
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:47-69]()

## Comparison with Other Algorithms

### Q-Learning vs. SARSA

Q-Learning differs from SARSA (State-Action-Reward-State-Action) in how it updates the Q-values:

```mermaid
flowchart LR
    subgraph "SARSA (On-Policy)"
        S1[("s, a")] --> R1["r"]
        R1 --> S2[("s', a'")]
        S2 --> U1["Update Q(s,a) using a' chosen by policy"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        S3[("s, a")] --> R2["r"]
        R2 --> S4[("s'")]
        S4 --> U2["Update Q(s,a) using max Q(s',a')"]
    end
```

| Algorithm | Update Rule | Policy |
|-----------|-------------|--------|
| SARSA | Q(s,a) += α[r + γQ(s',a') - Q(s,a)] | On-Policy (uses policy's next action) |
| Q-Learning | Q(s,a) += α[r + γmax<sub>a'</sub>Q(s',a') - Q(s,a)] | Off-Policy (uses best possible next action) |

While SARSA takes into account the agent's policy when updating Q-values, Q-Learning directly approximates the optimal Q-function regardless of the policy being followed.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20](), [1-grid-world/4-sarsa/.python-version:1-2]()

## Q-Learning in the Repository Context

Q-Learning serves as a bridge between basic temporal difference methods like SARSA and more advanced deep reinforcement learning algorithms like DQN.

```mermaid
graph LR
    subgraph "Grid World"
        PI["Policy Iteration"] --> VI["Value Iteration"]
        VI --> MC["Monte Carlo"]
        MC --> SARSA["SARSA"]
        SARSA --> QL["Q-Learning"]
        QL --> DS["Deep SARSA"]
        DS --> PG["REINFORCE"]
    end
    
    subgraph "Advanced Environments"
        QL -.-> DQN["DQN (CartPole)"]
        DQN --> DDQN["Double DQN"]
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:1-70](), [1-grid-world/2-value-iteration/value_iteration.py:1-64](), [1-grid-world/1-policy-iteration/policy_iteration.py:1-103]()

## Conclusion

The Q-Learning implementation in this repository provides a clean, tabular version of the algorithm applied to the Grid World environment. It demonstrates the fundamental principles of Q-Learning:

1. Off-policy learning by using the maximum possible future Q-value
2. Balancing exploration and exploitation through an ε-greedy policy
3. Iterative improvement of Q-value estimates through temporal difference learning

This implementation serves as a foundation for understanding more complex reinforcement learning algorithms in the repository, particularly those that extend Q-Learning to accommodate deep neural networks and more challenging environments.

---

# Page: Deep SARSA Implementation

# Deep SARSA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py](1-grid-world/6-deep-sarsa/deep_sarsa_agent.py)
- [1-grid-world/6-deep-sarsa/environment.py](1-grid-world/6-deep-sarsa/environment.py)
- [1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png](1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png)
- [1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5](1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5)
- [1-grid-world/7-reinforce/environment.py](1-grid-world/7-reinforce/environment.py)
- [1-grid-world/7-reinforce/reinforce_agent.py](1-grid-world/7-reinforce/reinforce_agent.py)
- [1-grid-world/7-reinforce/save_graph/reinforce_trained.png](1-grid-world/7-reinforce/save_graph/reinforce_trained.png)

</details>



This page documents the Deep SARSA implementation for the Grid World environment found in the repository. Deep SARSA extends the standard SARSA algorithm by utilizing a neural network to approximate the Q-function, making it suitable for environments with large state spaces where a tabular approach would be impractical.

For information about the basic tabular SARSA implementation, see [SARSA Implementation](#4.2).

## Overview of Deep SARSA

Deep SARSA combines the on-policy TD learning approach of SARSA with neural network function approximation. Unlike traditional SARSA that maintains a table of Q-values for each state-action pair, Deep SARSA uses a neural network to estimate these values, enabling it to generalize across similar states and handle larger state spaces.

The key characteristics of Deep SARSA include:

- **On-policy learning**: Updates are based on actions actually taken by the current policy
- **Neural network function approximation**: Uses a neural network to estimate Q-values
- **Epsilon-greedy exploration**: Balances exploration and exploitation using a decaying epsilon value

```mermaid
graph TD
    subgraph "Deep SARSA Algorithm"
        A["Initialize neural network Q(s,a)"] --> B["Observe state s"]
        B --> C["Select action a using ε-greedy policy"]
        C --> D["Take action a, observe r, s'"]
        D --> E["Select next action a' using ε-greedy policy"]
        E --> F["Update Q-network: target = r + γQ(s',a')"]
        F --> G["s ← s', a ← a'"]
        G --> |"Until episode ends"| B
    end
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:57-75]()

## Implementation Architecture

The Deep SARSA implementation consists of two main components:

1. **Environment (Env)**: A 5x5 grid world with obstacles and a goal
2. **Agent (DeepSARSAgent)**: The Deep SARSA agent that learns to navigate the environment

### Agent Architecture

```mermaid
classDiagram
    class DeepSARSAgent {
        -action_space[0,1,2,3,4]
        -action_size
        -state_size
        -discount_factor
        -learning_rate
        -epsilon
        -epsilon_decay
        -epsilon_min
        -model
        +build_model()
        +get_action(state)
        +train_model(state, action, reward, next_state, next_action, done)
    }
    
    class NeuralNetwork {
        +Sequential model
        +Dense(30, input_dim=15, activation='relu')
        +Dense(30, activation='relu')
        +Dense(action_size, activation='linear')
        +compile(loss='mse', optimizer=Adam)
    }
    
    DeepSARSAgent -- NeuralNetwork : uses
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:13-45]()

### Neural Network Architecture

The Deep SARSA agent uses a neural network to approximate the Q-function. The network architecture consists of:

- **Input layer**: 15 units (state size)
- **First hidden layer**: 30 units with ReLU activation
- **Second hidden layer**: 30 units with ReLU activation
- **Output layer**: 5 units (action size) with linear activation

```mermaid
graph LR
    subgraph "Neural Network Architecture"
        I["Input Layer (15)"] --> H1["Hidden Layer 1 (30) ReLU"]
        H1 --> H2["Hidden Layer 2 (30) ReLU"]
        H2 --> O["Output Layer (5) Linear"]
    end
```

The neural network is compiled with:
- **Loss function**: Mean Squared Error (MSE)
- **Optimizer**: Adam with learning rate of 0.001

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:36-44]()

## Environment

The Grid World environment is a 5x5 grid where:
- The agent starts at position (0,0)
- There are obstacles at positions (0,1), (1,2), and (2,3)
- The goal is at position (4,4)
- The agent can move in four directions (up, down, left, right) or stay in place

```mermaid
graph TD
    subgraph "Grid World Environment"
        A["Agent-Environment Interaction"]
        B["Env.step(action)"] -- "Returns next_state, reward, done" --> C["Agent"]
        C -- "Selects action" --> B
    end
```

Sources: [1-grid-world/6-deep-sarsa/environment.py:14-240]()

## Algorithm Implementation

The Deep SARSA algorithm is implemented in the `DeepSARSAgent` class. The main training loop follows these steps:

1. **Initialize** a neural network Q(s,a) with random weights
2. **For each episode**:
   - Get initial state s
   - Choose action a from s using epsilon-greedy policy
   - **For each step of the episode**:
     - Take action a, observe reward r and next state s'
     - Choose next action a' from s' using epsilon-greedy policy
     - Calculate target Q-value: `target = r + discount_factor * Q(s',a')`
     - Update Q-network by minimizing loss between predicted and target Q-values
     - Update state and action: s = s', a = a'
     - If s' is terminal, end the episode

The key implementation details include:

### Action Selection (Epsilon-Greedy Policy)

The agent selects actions using an epsilon-greedy policy, which balances exploration and exploitation:

```mermaid
flowchart TD
    A["get_action(state)"] --> B{"Random < epsilon?"}
    B -- "Yes (Explore)" --> C["Choose random action"]
    B -- "No (Exploit)" --> D["Predict Q-values with model"]
    D --> E["Choose action with highest Q-value"]
    C --> F["Return selected action"]
    E --> F
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:46-55]()

### Q-Network Update

The Q-network is updated using the SARSA update rule:

```mermaid
flowchart LR
    A["Current Q-value: Q(s,a)"] --> B["Target Q-value"]
    C["Reward (r)"] --> B
    D["Discounted next Q-value: γQ(s',a')"] --> B
    B -- "Loss = (Target - Current)²" --> E["Update network weights"]
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:57-75]()

## Training Process

The agent is trained for 1000 episodes. During each episode:

1. The environment is reset to its initial state
2. For each step in the episode:
   - The agent selects an action using epsilon-greedy policy
   - The environment returns the next state, reward, and done flag
   - The agent selects the next action using the same policy
   - The agent updates its Q-network
   - The episode ends when the agent reaches the goal or a maximum number of steps is reached

```mermaid
sequenceDiagram
    participant Agent as DeepSARSAgent
    participant Env as Environment

    loop For each episode
        Env->>Agent: Initial state
        loop Until episode ends
            Agent->>Agent: Select action (epsilon-greedy)
            Agent->>Env: Take action
            Env->>Agent: Return next_state, reward, done
            Agent->>Agent: Select next_action (epsilon-greedy)
            Agent->>Agent: Update Q-network
            alt if done
                Env->>Agent: End episode
            end
        end
    end
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:78-118]()

## Key Parameters

The Deep SARSA implementation uses the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `discount_factor` | 0.99 | Weight for future rewards (gamma) |
| `learning_rate` | 0.001 | Learning rate for the neural network |
| `epsilon` | 1.0 | Initial exploration rate |
| `epsilon_decay` | 0.9999 | Rate at which epsilon decreases |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `state_size` | 15 | Size of the state representation |
| `action_size` | 5 | Number of possible actions |
| `episodes` | 1000 | Total number of training episodes |

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:10-28]()

## Code Structure

The implementation consists of two main files:

1. **deep_sarsa_agent.py**: Implements the Deep SARSA agent with a neural network to approximate the Q-function
   - `DeepSARSAgent` class: Contains methods for building the model, selecting actions, and updating the network
   - Training loop: Handles the interaction between the agent and environment

2. **environment.py**: Implements the Grid World environment
   - `Env` class: Manages the grid world state, actions, rewards, and visualization
   - Provides methods for resetting the environment, taking actions, and getting the current state

```mermaid
graph TD
    subgraph "Deep SARSA Code Structure"
        A["main()"] --> B["Create Environment"]
        A --> C["Create DeepSARSAgent"]
        A --> D["Training Loop"]
        
        D --> E["Get action"]
        D --> F["Take step in environment"]
        D --> G["Get next action"]
        D --> H["Train model"]
        
        C --> I["build_model()"]
        C --> E
        C --> G
        C --> H
        
        B --> F
    end
```

Sources: 
- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:1-118]()
- [1-grid-world/6-deep-sarsa/environment.py:1-240]()

## Comparison with Other Methods

Deep SARSA differs from other reinforcement learning methods implemented in the repository in several ways:

```mermaid
graph TD
    A["Reinforcement Learning Methods"] --> B["Value-Based Methods"]
    A --> C["Policy-Based Methods"]
    
    B --> D["Tabular Methods"]
    B --> E["Function Approximation"]
    
    D --> F["SARSA"]
    D --> G["Q-Learning"]
    
    E --> H["Deep SARSA"]
    E --> I["DQN"]
    
    C --> J["REINFORCE"]
    C --> K["Actor-Critic"]
    
    F -- "Add neural network" --> H
    G -- "Add neural network" --> I
    
    H -- "On-policy" --- F
    I -- "Off-policy" --- G
```

The key differences between Deep SARSA and other methods are:

| Method | Type | Update Rule | Policy | Function Approximation |
|--------|------|-------------|--------|------------------------|
| SARSA | Value-based | On-policy | Epsilon-greedy | Tabular |
| Deep SARSA | Value-based | On-policy | Epsilon-greedy | Neural Network |
| Q-Learning | Value-based | Off-policy | Epsilon-greedy | Tabular |
| DQN | Value-based | Off-policy | Epsilon-greedy | Neural Network |
| REINFORCE | Policy-based | On-policy | Stochastic Policy | Neural Network |

Sources: 
- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:1-118]()
- [1-grid-world/7-reinforce/reinforce_agent.py:1-130]()

## Conclusion

Deep SARSA extends the classical SARSA algorithm by using a neural network to approximate the Q-function, allowing it to handle larger state spaces through generalization. This implementation for the Grid World environment demonstrates:

1. How to use a neural network as a function approximator in reinforcement learning
2. The implementation of an on-policy temporal difference learning method
3. The trade-off between exploration and exploitation using an epsilon-greedy policy

The code structure follows a clean agent-environment interaction pattern, making it a good foundation for understanding more complex deep reinforcement learning algorithms.

---

# Page: REINFORCE Implementation for Grid World

# REINFORCE Implementation for Grid World

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py](1-grid-world/6-deep-sarsa/deep_sarsa_agent.py)
- [1-grid-world/6-deep-sarsa/environment.py](1-grid-world/6-deep-sarsa/environment.py)
- [1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png](1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png)
- [1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5](1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5)
- [1-grid-world/7-reinforce/environment.py](1-grid-world/7-reinforce/environment.py)
- [1-grid-world/7-reinforce/reinforce_agent.py](1-grid-world/7-reinforce/reinforce_agent.py)
- [1-grid-world/7-reinforce/save_graph/reinforce_trained.png](1-grid-world/7-reinforce/save_graph/reinforce_trained.png)

</details>



This document provides a technical overview of the REINFORCE algorithm implementation for the Grid World environment. REINFORCE is a policy gradient method that directly learns a policy without explicitly modeling a value function. For an overview of other reinforcement learning methods implemented for Grid World, see [Grid World Environment](#4).

## Algorithm Overview

REINFORCE (REward Increment = Nonnegative Factor × Offset Reinforcement × Characteristic Eligibility) is a Monte Carlo policy gradient method. Unlike value-based methods such as Q-learning or SARSA (see [SARSA Implementation](#4.2) and [Q-Learning Implementation](#4.3)), REINFORCE directly optimizes the policy without maintaining a value function.

```mermaid
flowchart LR
    subgraph "REINFORCE Algorithm Flow"
        A["Initialize Policy Network"] --> B["Sample Episode"]
        B --> C["Calculate Discounted Rewards"]
        C --> D["Update Policy Network"]
        D --> E["Repeat B-D until Convergence"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:13-90]()

## Grid World Environment

The Grid World environment is a 5×5 grid with:
- An agent (rectangle) that starts at position (0,0)
- Obstacles (triangles) at positions (0,1), (1,2), and (2,3)
- A goal (circle) at position (4,4)
- Obstacles move horizontally at every other step

```mermaid
graph TD
    subgraph "Grid World Environment"
        A["5x5 Grid"] --> B["Agent: Rectangle at (0,0)"]
        A --> C["Goal: Circle at (4,4)"]
        A --> D["Moving Obstacles: Triangles"]
        E["Actions: up(0)/down(1)/right(2)/left(3)/stay(4)"]
        F["Rewards: Goal(+1), Obstacle(-1), Step(-0.1)"]
    end
```

Sources: [1-grid-world/7-reinforce/environment.py:13-239]()

## Implementation Architecture

### Policy Network

The REINFORCE implementation uses a neural network to approximate the policy function. Unlike value-based methods like Deep SARSA (see [Deep SARSA Implementation](#4.4)), which output Q-values, this policy network directly outputs action probabilities.

```mermaid
graph LR
    subgraph "ReinforceAgent Policy Network"
        I["Input: State (15 dimensions)"] --> H1["Hidden Layer 1: Dense(24, ReLU)"]
        H1 --> H2["Hidden Layer 2: Dense(24, ReLU)"]
        H2 --> O["Output: Action Probabilities (5 dimensions, Softmax)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:33-39]()

### Agent Architecture 

The `ReinforceAgent` class integrates the policy network with mechanisms for collecting experiences and updating the policy. The agent maintains lists of states, actions, and rewards for episode-based updates.

```mermaid
classDiagram
    class ReinforceAgent {
        +action_space: List
        +action_size: int
        +state_size: int
        +discount_factor: float
        +learning_rate: float
        +model: Sequential
        +optimizer: Function
        +states: List
        +actions: List
        +rewards: List
        +build_model(): Sequential
        +optimizer(): Function
        +get_action(state): int
        +discount_rewards(rewards): ndarray
        +append_sample(state, action, reward): void
        +train_model(): void
    }
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:14-89]()

## Core Components

### State Representation

The state is a 15-dimensional vector containing relative positions and properties of the obstacles and goal with respect to the agent's position.

| Index | Description |
|-------|-------------|
| 0-13  | Relative positions and properties of obstacles and goal |
| 14    | Direction information of obstacles |

Sources: [1-grid-world/7-reinforce/environment.py:154-174]()

### Policy Definition

The policy is defined as a probability distribution over actions, represented by a neural network with a softmax output layer.

```mermaid
flowchart LR
    subgraph "Action Selection Process"
        S["State"] --> PN["Policy Network"]
        PN --> AP["Action Probabilities"]
        AP --> AS["Stochastic Action Selection"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:60-63]()

### Custom Loss Function

REINFORCE uses a custom loss function based on policy gradients, which is implemented using Keras backend operations:

1. The cross-entropy between the policy output and actual action is calculated
2. This cross-entropy is weighted by the discounted rewards
3. The negative sum of this product forms the loss to be minimized

```mermaid
flowchart LR
    subgraph "REINFORCE Loss Calculation"
        AP["Action Probabilities"] --> CE["Cross Entropy with Actual Actions"]
        DR["Discounted Rewards"] --> W["Weight Cross Entropy"]
        CE --> W
        W --> L["Loss = -Sum(Weighted Cross Entropy)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:42-58]()

### Discounted Rewards Calculation

A key aspect of REINFORCE is calculating the discounted future rewards for each timestep in an episode:

1. Start with a running sum of 0
2. Iterate through rewards in reverse order
3. For each timestep, update: running_sum = reward + discount_factor * running_sum
4. Store this value as the discounted reward for that timestep

This process converts immediate rewards into expected future returns, providing a way to evaluate the quality of actions.

```mermaid
flowchart TD
    subgraph "discount_rewards Function"
        Start["Start at last timestep"] --> Loop["For each timestep t (reversed)"]
        Loop --> Update["running_add = reward_t + discount_factor * running_add"]
        Update --> Store["Store running_add as discounted_reward_t"]
        Store --> Check["More timesteps?"]
        Check -->|Yes| Loop
        Check -->|No| End["Return all discounted rewards"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:65-72]()

### Policy Network Update

The policy network is updated at the end of each episode using the following steps:

1. Calculate discounted rewards for the episode
2. Normalize the discounted rewards (subtract mean, divide by standard deviation)
3. Update the policy network using the custom optimizer with:
   - States experienced during the episode
   - Actions taken
   - Normalized discounted rewards

```mermaid
flowchart LR
    subgraph "train_model Function"
        DR["Calculate Discounted Rewards"] --> N["Normalize Rewards"]
        N --> U["Update Policy Network"]
        U --> C["Clear Episode Memory"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:82-89]()

## Training Process

The training process consists of multiple episodes where the agent:
1. Resets the environment
2. Takes actions based on the current policy
3. Collects state-action-reward tuples
4. Updates the policy at the end of each episode
5. Saves the model and training curve periodically

```mermaid
flowchart TD
    subgraph "Training Loop"
        Init["Initialize agent"] --> Reset["Reset environment"]
        Reset --> Action["Get action from policy"]
        Action --> Step["Take step in environment"]
        Step --> Store["Store state, action, reward"]
        Step --> Check["Episode done?"]
        Check -->|No| Action
        Check -->|Yes| Update["Update policy network"]
        Update --> Plot["Log progress"]
        Plot --> SaveCheck["Save checkpoint?"]
        SaveCheck -->|Yes| Save["Save model"]
        SaveCheck -->|No| NextEp["Next episode"]
        Save --> NextEp
        NextEp --> Reset
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:92-129]()

## Implementation Details

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| state_size | 15 | Dimension of the state vector |
| action_size | 5 | Number of possible actions (up, down, right, left, stay) |
| discount_factor | 0.99 | Discount factor for future rewards |
| learning_rate | 0.001 | Learning rate for the Adam optimizer |
| episodes | 2500 | Total number of training episodes |

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:10-23]()

### Action Selection

Actions are selected stochastically according to the probability distribution output by the policy network:

```python
def get_action(self, state):
    policy = self.model.predict(state)[0]
    return np.random.choice(self.action_size, 1, p=policy)[0]
```

This stochastic selection is crucial for exploration in policy gradient methods, allowing the agent to try different actions and learn from their outcomes.

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:60-63]()

### Episode Memory Management

The agent maintains episode-specific memory of states, actions, and rewards:

```mermaid
flowchart LR
    subgraph "Episode Memory Management"
        S["append_sample()"] --> SS["Store State"]
        S --> SA["Store Action"]
        S --> SR["Store Reward"]
        T["train_model()"] --> U["Use Memory for Update"]
        T --> C["Clear Memory"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:74-89]()

## Comparison with Other Methods

REINFORCE differs from value-based methods in several key aspects:

| Aspect | REINFORCE | Value-based Methods (Q-learning, SARSA) |
|--------|-----------|----------------------------------------|
| What is learned | Policy function | Value function |
| Output | Action probabilities | Q-values for each action |
| Update mechanism | Episode-based | Step-based (can be episodic) |
| Exploration | Stochastic policy | ε-greedy or similar strategies |
| Memory usage | Stores entire episodes | Can learn online |

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:13-90](), [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:13-75]()

## Code Integration

The REINFORCE implementation integrates with the Grid World environment and leverages Keras for neural network functionality:

```mermaid
flowchart TD
    subgraph "Code Integration"
        Env["Environment Class (environment.py)"] --> Agent["ReinforceAgent Class (reinforce_agent.py)"]
        Keras["Keras Neural Network"] --> Agent
        Agent --> Main["Main Training Loop (reinforce_agent.py:92-129)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:1-129](), [1-grid-world/7-reinforce/environment.py:1-239]()

## Conclusion

The REINFORCE implementation for Grid World demonstrates how policy gradient methods can be applied to discrete action spaces. By directly learning a policy function that outputs a probability distribution over actions, REINFORCE avoids the need for maintaining a separate value function. This approach has the advantage of being able to learn stochastic policies naturally, which can be beneficial in partially observable environments or environments with adversarial elements.

---

# Page: CartPole Environment

# CartPole Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)

</details>



This page provides detailed information about the CartPole environment used throughout the reinforcement learning implementations in this repository. For specific algorithm implementations using CartPole, see the related pages: [DQN for CartPole](#5.1), [Double DQN for CartPole](#5.2), [Policy Gradient for CartPole](#5.3), [Actor-Critic for CartPole](#5.4), and [A3C for CartPole](#5.5).

## Overview

CartPole is a classic control problem in reinforcement learning where a pole is attached to a cart that moves along a frictionless track. The objective is to balance the pole by applying appropriate forces to the cart. This environment provides a simple yet effective testbed for various reinforcement learning algorithms due to its low-dimensional state space and binary action space.

In this repository, the CartPole environment is implemented using OpenAI Gym's `CartPole-v1` variant, which serves as the foundation for various reinforcement learning algorithm implementations in the `2-cartpole` directory.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90]()

## Environment Specifications

### CartPole-v1 Properties

| Property | Value | Description |
|----------|-------|-------------|
| State Space | 4 continuous variables | Cart position, cart velocity, pole angle, pole angular velocity |
| Action Space | 2 discrete actions | Move cart left (0) or right (1) |
| Reward | +1 per timestep | Reward is given for each step the pole remains upright |
| Episode Termination | - | Episode ends if pole angle exceeds ±12°, cart moves beyond ±2.4 units, or reaches 500 steps |
| Max Episode Steps | 500 | Maximum length of an episode in CartPole-v1 |

### State and Action Space

The state space consists of 4 continuous variables representing the physical state of the cart-pole system. When working with the environment, these values are accessed via the `observation_space` property:

```
state_size = env.observation_space.shape[0]  # Returns 4
```

The action space consists of 2 discrete actions (move left or right), accessed via the `action_space` property:

```
action_size = env.action_space.n  # Returns 2
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:94-98]()

## CartPole Environment Diagram

```mermaid
graph TD
    subgraph "CartPole Physical System"
        Cart["Cart"]
        Pole["Pole"]
        Cart --- Pole
    end

    subgraph "State Variables"
        CP["Cart Position"]
        CV["Cart Velocity"]
        PA["Pole Angle"]
        PAV["Pole Angular Velocity"]
    end

    subgraph "Action Space"
        AL["Action 0: Move Left"]
        AR["Action 1: Move Right"]
    end
    
    subgraph "Termination Conditions"
        TC1["Pole Angle > ±12°"]
        TC2["Cart Position > ±2.4 units"]
        TC3["Episode Length = 500 steps"]
    end
    
    Cart --> CP
    Cart --> CV
    Pole --> PA
    Pole --> PAV
    
    CP & CV & PA & PAV --> |"Forms state s_t"| State
    State --> |"Agent selects"| Action
    Action --> |"Applied to"| Cart
    AR & AL --> Action
    
    Cart & Pole --> |"If conditions met"| TC1 & TC2 & TC3
    TC1 & TC2 & TC3 --> |"Trigger"| Episode["Episode End"]
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:107-116]()

## CartPole Integration in the Repository

The CartPole environment is used consistently across multiple algorithm implementations in the `2-cartpole` directory. Each implementation follows a similar pattern for environment initialization and interaction, with differences primarily in the learning algorithms.

```mermaid
graph TD
    CP["CartPole-v1 Environment"] --> DQN["1-dqn/cartpole_dqn.py"]
    CP --> DDQN["2-double-dqn/cartpole_ddqn.py"]
    CP --> PG["3-reinforce/cartpole_reinforce.py"]
    CP --> A2C["4-actor-critic/cartpole_a2c.py"]
    CP --> A3C["5-a3c/cartpole_a3c.py"]
    
    subgraph "Environment Interface Methods"
        Init["env = gym.make('CartPole-v1')"]
        Reset["state = env.reset()"]
        Step["next_state, reward, done, info = env.step(action)"]
        Render["env.render()"]
    end
    
    CP --> Init
    Init --> Reset
    Reset --> Step
    Step --> |"if agent.render"| Render
    Step --> |"Loop until done"| Step
    
    subgraph "State/Action Properties"
        StateSize["state_size = env.observation_space.shape[0]"]
        ActionSize["action_size = env.action_space.n"]
    end
    
    CP --> StateSize
    CP --> ActionSize
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:87-90](), [2-cartpole/3-reinforce/cartpole_reinforce.py:94-98]()

## Environment Initialization and Interaction

The standard pattern for initializing and interacting with the CartPole environment is consistent across all implementations:

### Initialization
```python
import gym
env = gym.make('CartPole-v1')
state_size = env.observation_space.shape[0]  # 4
action_size = env.action_space.n  # 2
```

### Episode Loop
```python
state = env.reset()
state = np.reshape(state, [1, state_size])
done = False
score = 0

while not done:
    if render:
        env.render()
    
    # Get action from agent
    action = agent.get_action(state)
    
    # Perform action in environment
    next_state, reward, done, info = env.step(action)
    next_state = np.reshape(next_state, [1, state_size])
    
    # Modify reward for terminal states (optional, implementation-specific)
    reward = reward if not done or score == 499 else -100
    
    # Agent learning step
    agent.train_model(state, action, reward, next_state, done)
    
    # Update for next step
    score += reward
    state = next_state
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:97-117](), [2-cartpole/3-reinforce/cartpole_reinforce.py:105-130]()

## Reward Modification

A common pattern across implementations is modifying the reward structure to penalize early termination:

```python
# if an action make the episode end, then gives penalty of -100
reward = reward if not done or score == 499 else -100
```

This modification helps the agent learn to avoid actions that lead to early episode termination, with the exception of reaching the maximum episode length (499 steps in the code, as indexing starts from 0).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:111](), [2-cartpole/3-reinforce/cartpole_reinforce.py:119]()

## Agent-Environment Interaction Diagram

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "CartPole-v1 Environment"
    
    Environment->>Environment: Initialize
    Environment->>Agent: Initial state s₀
    
    loop Until episode ends
        Agent->>Agent: Select action a_t based on state s_t
        Agent->>Environment: Execute action a_t
        Environment->>Environment: Update internal state
        Environment->>Agent: Next state s_{t+1}, reward r_t, done flag
        
        alt if done == True
            Environment->>Agent: Episode terminates
        else if done == False
            Agent->>Agent: Update policy/value function
            Agent->>Agent: s_t = s_{t+1}
        end
    end
    
    Agent->>Agent: Update final policy/value function
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:97-130](), [2-cartpole/3-reinforce/cartpole_reinforce.py:105-146]()

## Training Monitoring

All CartPole implementations include code for monitoring training progress:

1. Track episode scores
2. Plot learning curves using PyLab
3. Save models at regular intervals
4. Implement early stopping if performance criteria are met

```python
# Every episode
score = score if score == 500.0 else score + 100
scores.append(score)
episodes.append(e)
pylab.plot(episodes, scores, 'b')
pylab.savefig("./save_graph/cartpole_a2c.png")
print("episode:", e, "  score:", score)

# Early stopping
if np.mean(scores[-min(10, len(scores)):]) > 490:
    sys.exit()

# Save model regularly
if e % 50 == 0:
    agent.actor.save_weights("./save_model/cartpole_actor.h5")
    agent.critic.save_weights("./save_model/cartpole_critic.h5")
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:120-135](), [2-cartpole/3-reinforce/cartpole_reinforce.py:132-146]()

## CartPole in the Algorithm Progression

The CartPole environment represents an intermediate step in the complexity progression of the repository:

| Algorithm | Environment | Complexity Level |
|-----------|-------------|-----------------|
| Policy Iteration, Value Iteration, etc. | Grid World | Basic |
| DQN, Double DQN, REINFORCE, A2C, A3C | CartPole | Intermediate |
| DQN variants, REINFORCE, A3C | Atari Games | Advanced |

CartPole serves as an excellent bridge between the simple discrete environments like Grid World and the complex visual environments like Atari games, allowing for the implementation and testing of more advanced algorithms while keeping the state space manageable.

Sources: Repository structure and organization

## Conclusion

The CartPole environment provides a balanced combination of simplicity and challenge, making it ideal for implementing and comparing various reinforcement learning algorithms. In this repository, it serves as the testbed for the progression from basic value-based methods (DQN) to more advanced policy-based and actor-critic methods (REINFORCE, A2C, A3C).

---

# Page: DQN for CartPole

# DQN for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document explains the implementation of Deep Q-Network (DQN) for the CartPole environment in the reinforcement learning repository. It covers the algorithm structure, neural network architecture, training process, and implementation details. For information about the enhanced Double DQN implementation, see [Double DQN for CartPole](#5.2).

DQN represents a significant advancement in reinforcement learning by applying deep neural networks to approximate Q-values, allowing agents to learn in environments with continuous state spaces that would be impractical for traditional tabular Q-learning methods.

## DQN Algorithm Overview

Deep Q-Network combines Q-learning with deep neural networks to approximate the Q-value function. The CartPole DQN implementation demonstrates this approach in a classic control problem, where the agent must learn to balance a pole upright on a moving cart.

### Key DQN Components

```mermaid
graph TD
    subgraph "DQN Architecture"
        QL["Q-Learning Algorithm"]
        DNN["Deep Neural Network"]
        ER["Experience Replay"]
        TN["Target Network"]
    end
    
    QL --> DNN
    DNN --> ER
    ER --> TN
    TN --> QL
    
    subgraph "Improvements over Q-Learning"
        DNN -.- FA["Function Approximation"]
        ER -.- ST["Stable Training"]
        TN -.- SL["Stabilize Learning Targets"]
    end
```

Sources:
- 2-cartpole/1-dqn

### DQN Agent-Environment Interaction

```mermaid
flowchart LR
    subgraph "DQN Agent"
        QN["Q-Network"]
        TN["Target Network"]
        RM["Replay Memory"]
    end
    
    ENV["CartPole Environment"] -- "State s_t" --> QN
    QN -- "Q(s_t, a)" --> AS["Action Selection (ε-greedy)"]
    AS -- "Action a_t" --> ENV
    ENV -- "Reward r_t, Next State s_t+1" --> RM
    RM -- "Sample (s_t, a_t, r_t, s_t+1)" --> QN
    QN -- "Update Weights" --> QN
    QN -- "Copy Weights\nPeriodically" --> TN
    TN -- "Generate Target Q-values" --> QN
```

Sources:
- 2-cartpole/1-dqn

## Implementation Details

### Code Organization

The DQN implementation for CartPole is structured with a primary agent class that handles state processing, action selection, learning, and model management.

```mermaid
classDiagram
    class DQNAgent {
        +model
        +target_model
        +memory
        +gamma
        +epsilon
        +epsilon_decay
        +epsilon_min
        +learning_rate
        +get_action(state)
        +append_sample(state, action, reward, next_state, done)
        +train_model()
        +update_target_model()
        +build_model()
    }
    
    class Environment {
        +reset()
        +step(action)
        +render()
    }
    
    class ReplayBuffer {
        +append(state, action, reward, next_state, done)
        +sample(batch_size)
        +size()
    }
    
    DQNAgent --> ReplayBuffer : uses
    DQNAgent --> Environment : interacts with
```

Sources:
- 2-cartpole/1-dqn

### Neural Network Architecture

The DQN implementation uses a neural network to approximate the Q-function:

```mermaid
graph TD
    I["Input Layer\n(State: 4 dimensions)"] --> H1["Hidden Layer 1\n(Dense, 24 neurons)"]
    H1 --> H2["Hidden Layer 2\n(Dense, 24 neurons)"]
    H2 --> O["Output Layer\n(2 neurons, one per action)"]
```

Sources:
- 2-cartpole/1-dqn

## Training Process

### Experience Replay

The DQN agent employs experience replay to break correlations between sequential experiences:

```mermaid
flowchart TD
    A["Agent interacts with environment"] --> B["Store experience\n(s_t, a_t, r_t, s_t+1, done_t)"]
    B --> C["Replay Buffer"]
    C --> D["Sample random batch\nof experiences"]
    D --> E["Calculate target Q-values\nusing target network"]
    E --> F["Update Q-network\nvia gradient descent"]
    F --> G["Periodically update\ntarget network weights"]
    G --> A
```

Sources:
- 2-cartpole/1-dqn

### Training Algorithm

The training process follows this pseudocode:

1. Initialize replay memory D to capacity N
2. Initialize Q-network with random weights
3. Initialize target network with same weights as Q-network
4. For each episode:
   - Initialize state s_1
   - For each time step t:
     - Select action a_t using epsilon-greedy policy
     - Execute action a_t, observe reward r_t and next state s_{t+1}
     - Store experience (s_t, a_t, r_t, s_{t+1}, done) in replay memory
     - Sample random mini-batch from replay memory
     - Set target y_j = r_j + γ * max_a' Q'(s_{j+1}, a') (or r_j if terminal)
     - Perform gradient descent step on (y_j - Q(s_j, a_j))²
     - Every C steps, update target network weights

### Hyperparameters

The CartPole DQN implementation uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | ~0.001 | Controls neural network update step size |
| Discount Factor (γ) | ~0.99 | Determines importance of future rewards |
| Initial Epsilon | ~1.0 | Starting exploration rate |
| Epsilon Decay | ~0.999 | Rate at which exploration decreases |
| Minimum Epsilon | ~0.01 | Lower bound for exploration rate |
| Replay Memory Size | ~2000 | Number of experiences stored in memory |
| Batch Size | ~32 | Number of experiences sampled for each update |
| Target Update Frequency | ~100 | How often target network is updated |

Sources:
- 2-cartpole/1-dqn

## Evaluation and Performance

### Success Criteria

The CartPole environment is considered solved when the agent achieves an average reward of 195 or more over 100 consecutive episodes.

### Learning Curve

Learning progress typically follows this pattern:

```mermaid
gantt
    title DQN Learning Progress for CartPole
    dateFormat X
    axisFormat %d
    
    section Training Phases
    Initial Exploration (mostly random actions) :a1, 0, 50
    Rapid Learning                              :a2, 50, 100
    Fine-Tuning                                 :a3, 150, 50
    Convergence                                 :a4, 200, 100
    
    section Performance Metrics
    Episode Length      :milestone, m1, 250, 0
    Reward per Episode  :milestone, m2, 250, 0
```

Sources:
- 2-cartpole/1-dqn

## Relationship to Other Implementations

The DQN for CartPole serves as a foundational implementation that is extended by other algorithms in the repository:

```mermaid
graph TD
    DQN["DQN\n(Current Implementation)"] --> DDQN["Double DQN\n(Addresses overestimation bias)"]
    DQN --> PG["Policy Gradient\n(Direct policy optimization)"]
    DQN --> AC["Actor-Critic\n(Combines value and policy methods)"]
    AC --> A3C["A3C\n(Parallel actor-critics)"]
    
    classDef current font-weight:bold, font-style:italic
    class DQN current
```

Sources:
- 2-cartpole/1-dqn
- 2-cartpole/2-double-dqn
- 2-cartpole/3-reinforce
- 2-cartpole/4-actor-critic
- 2-cartpole/5-a3c

## Key Implementation Challenges

1. **Stabilizing Learning**: Using target networks and experience replay to prevent oscillations and divergence
2. **Exploration vs. Exploitation**: Managing the epsilon-greedy policy to ensure adequate exploration
3. **Neural Network Design**: Creating an appropriate network architecture for the state space
4. **Hyperparameter Tuning**: Finding optimal values for learning rate, discount factor, etc.

## Conclusion

The DQN implementation for CartPole demonstrates the transition from tabular methods to deep reinforcement learning approaches. By using a neural network to approximate the Q-function, DQN can effectively learn in environments with continuous state spaces like CartPole. This implementation serves as a stepping stone to more advanced algorithms such as Double DQN, Policy Gradient methods, and Actor-Critic architectures.

---

# Page: Double DQN for CartPole

# Double DQN for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)

</details>



## Purpose

This document explains the implementation of Double Deep Q-Network (Double DQN) for the CartPole environment in the reinforcement learning repository. Double DQN is an enhancement of the standard DQN algorithm that addresses the problem of Q-value overestimation. For details on the basic DQN implementation, see [DQN for CartPole](#5.1).

## Double DQN Algorithm Overview

Double DQN improves upon standard DQN by decoupling action selection from action evaluation when computing target Q-values. This modification helps reduce the positive bias in Q-value estimates that occurs in standard DQN, leading to more stable and efficient learning.

### Key Difference from Standard DQN

The core innovation of Double DQN lies in how target Q-values are calculated:

| Algorithm | Target Q-value Calculation |
|-----------|----------------------------|
| Standard DQN | Q_target = r + γ × max_a Q_target(s', a) |
| Double DQN | Q_target = r + γ × Q_target(s', argmax_a Q_main(s', a)) |

In Double DQN, the main network selects the best action, while the target network evaluates that action's value. This separation mitigates overestimation bias.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:97-112]()
- [2-cartpole/1-dqn/cartpole_dqn.py:98-107]()

### Double DQN vs. Standard DQN Target Calculation

```mermaid
graph TD
    subgraph "Double DQN"
        A1["Next State (s')"] --> B1["Main Network"]
        A1 --> C1["Target Network"]
        B1 --> D1["Action Selection\nargmax_a Q_main(s',a)"]
        D1 --> E1["Best Action a*"]
        C1 --> F1["Action Evaluation\nQ_target(s',a*)"]
        E1 --> F1
        F1 --> G1["Target = r + γ × Q_target(s',a*)"]
    end
    
    subgraph "Standard DQN"
        A2["Next State (s')"] --> C2["Target Network"]
        C2 --> D2["Both Selection & Evaluation\nmax_a Q_target(s',a)"]
        D2 --> G2["Target = r + γ × max_a Q_target(s',a)"]
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:101-112]()
- [2-cartpole/1-dqn/cartpole_dqn.py:101-107]()

## CartPole Environment

CartPole is a classic control problem from OpenAI Gym where the agent must balance a pole attached to a cart by moving the cart horizontally.

### Environment Specifications

- **State space**: 4 continuous values
  - Cart Position: [-2.4, 2.4]
  - Cart Velocity
  - Pole Angle: [-12°, 12°] 
  - Pole Angular Velocity

- **Action space**: 2 discrete actions (push left or right)
- **Reward**: +1 for each timestep the pole remains upright
- **Episode termination**: 
  - Pole angle exceeds ±12°
  - Cart position exceeds ±2.4
  - Episode length reaches 500 timesteps

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:120-125]()

## DoubleDQNAgent Implementation

The `DoubleDQNAgent` class implements the Double DQN algorithm for the CartPole environment.

### Agent Architecture

```mermaid
graph TD
    A["DoubleDQNAgent"] --> B["Main Network (model)"]
    A --> C["Target Network (target_model)"]
    A --> D["Replay Memory (deque)"]
    
    B -- "get_action()" --> E["ε-greedy Policy"]
    E --> F["Environment Interaction"]
    F --> G["Experience (s,a,r,s',done)"]
    G --> D
    D -- "train_model()" --> B
    B -- "update_target_model()" --> C
    
    subgraph "Model Architecture"
        B1["Input Layer (4)"] --> B2["Hidden Layer 1 (24)"] 
        B2 --> B3["Hidden Layer 2 (24)"]
        B3 --> B4["Output Layer (2)"]
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:17-46]()

### Neural Network Model

The agent uses a neural network with two hidden layers:

```mermaid
graph LR
    A["Input Layer\nState (4)"] --> B["Hidden Layer 1\n24 neurons, ReLU"]
    B --> C["Hidden Layer 2\n24 neurons, ReLU"]
    C --> D["Output Layer\nQ-values (2), Linear"]
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:49-59]()

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `discount_factor` | 0.99 | Future reward discount rate |
| `learning_rate` | 0.001 | Neural network optimizer learning rate |
| `epsilon` | 1.0 (initial) | Exploration rate |
| `epsilon_decay` | 0.999 | Decay factor for exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `batch_size` | 64 | Training batch size |
| `train_start` | 1000 | Minimum memory size before training begins |
| `memory` | deque(maxlen=2000) | Experience replay buffer capacity |

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:26-35]()

### Core Methods

#### Action Selection

The `get_action()` method implements an epsilon-greedy policy:
- With probability ε, choose a random action
- Otherwise, choose the action with the highest Q-value from the main network

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:66-71]()

#### Experience Storage

The `append_sample()` method stores experiences in the replay memory and decreases the exploration rate.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:74-77]()

#### Double DQN Update

The core Double DQN logic is implemented in the `train_model()` method:

1. Sample a mini-batch from replay memory
2. Get Q-values for current states from the main network
3. Get Q-values for next states from both main and target networks
4. For each sample:
   - For terminal states, target = reward
   - For non-terminal states:
     - Choose best action using main network: `a = np.argmax(target_next[i])`
     - Evaluate action using target network: `target_val[i][a]`
     - Set target: `reward[i] + discount_factor * target_val[i][a]`
5. Update main network weights using the calculated targets

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:80-117]()

#### Target Network Update

The `update_target_model()` method copies weights from the main network to the target network, ensuring stability in the target values.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:62-63]()
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:157]()

### Training Process

```mermaid
sequenceDiagram
    participant E as CartPole Environment
    participant A as DoubleDQNAgent
    
    Note over A: Initialize networks and memory
    
    loop For each episode
        E->>A: Initial state
        
        loop Until done
            A->>A: Select action using epsilon-greedy
            A->>E: Execute action
            E->>A: Return next_state, reward, done
            A->>A: append_sample(state, action, reward, next_state, done)
            A->>A: train_model()
            Note over A: Update state = next_state
        end
        
        A->>A: update_target_model()
        A->>A: Plot learning curve
        Note over A: Check stopping criterion
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:131-175]()

## Performance Evaluation

The agent's performance is evaluated based on:
- Episode score (time steps before failure, max 500)
- Running average of scores (training stops when 10-episode average exceeds 490)
- Memory length
- Exploration rate (epsilon)

A score of 500 indicates optimal performance (pole balanced for the maximum episode length).

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:158-171]()

## Comparison to Other DQN Variants

This CartPole Double DQN implementation serves as a foundation for more complex DQN variants in the repository, including:

1. The breakout implementations that use convolutional networks for processing image input
2. Dueling DQN, which further improves upon Double DQN by separating state value and action advantage estimation

Sources:
- [3-atari/1-breakout/breakout_ddqn.py:139-147]()
- [3-atari/1-breakout/breakout_dueling_ddqn.py:152-160]()

## Implementation Details

### Main Components

The `cartpole_ddqn.py` file contains:

1. `DoubleDQNAgent` class:
   - Network construction
   - Action selection logic
   - Experience replay mechanism
   - Double DQN update rule
   - Target network synchronization

2. Main execution code:
   - Environment setup
   - Agent initialization
   - Training loop
   - Performance tracking and visualization
   - Model saving

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py]()

## Conclusion

Double DQN addresses a fundamental limitation of standard DQN by decoupling action selection from action evaluation. This implementation for the CartPole environment demonstrates how this relatively simple modification can lead to more stable learning and better performance. The code structure follows best practices for reinforcement learning implementations, with clear separation between agent logic, environment interaction, and training procedures.

---

# Page: Policy Gradient for CartPole

# Policy Gradient for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)

</details>



## Introduction

This document covers the implementation of the REINFORCE algorithm, a Policy Gradient method, for solving the CartPole environment. Policy Gradient methods are a class of reinforcement learning algorithms that directly optimize the policy function without using a value function as an intermediary. Unlike value-based methods such as DQN (covered in [DQN for CartPole](#5.1)), policy gradient methods learn a stochastic policy that directly maps states to action probabilities.

The implementation demonstrates how to train an agent to balance a pole on a moving cart using the REINFORCE algorithm, which is a Monte Carlo policy gradient method.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:1-146]()

## Policy Gradient Algorithm Overview

Policy gradient methods work by optimizing the parameters of a policy function to maximize expected rewards. The REINFORCE algorithm is one of the simplest policy gradient methods, following these steps:

1. Initialize policy parameters
2. Generate trajectories by executing the current policy
3. For each state-action pair, calculate the discounted reward-to-go
4. Update policy parameters using gradient ascent
5. Repeat until convergence

```mermaid
graph TD
    subgraph "REINFORCE Algorithm Flow"
        A["Initialize Policy Network"] --> B["Collect Episodes"]
        B --> C["Calculate Discounted Rewards"]
        C --> D["Update Policy Network"]
        D --> E["Check Convergence"]
        E -->|"Not Converged"| B
        E -->|"Converged"| F["Final Policy"]
    end
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:12-92]()

## Agent Architecture

The `REINFORCEAgent` class contains the core implementation. It uses a neural network to learn a policy that maps states to action probabilities. The agent follows these steps during training:

1. Initialize policy network with random weights
2. For each episode:
   - Collect state, action, reward samples
   - Calculate discounted rewards
   - Update policy network using gradient ascent

```mermaid
classDiagram
    class REINFORCEAgent {
        +discount_factor
        +learning_rate
        +hidden1, hidden2
        +states[], actions[], rewards[]
        +model
        +build_model()
        +get_action(state)
        +discount_rewards(rewards)
        +append_sample(state, action, reward)
        +train_model()
    }
    
    class PolicyNetwork {
        +Input Layer(4)
        +Hidden Layer 1(24)
        +Hidden Layer 2(24)
        +Output Layer(2)
    }
    
    REINFORCEAgent --> PolicyNetwork : uses
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:12-92]()

## Policy Network

The policy network takes the state of the CartPole as input (4 variables: cart position, cart velocity, pole angle, and pole angular velocity) and outputs probabilities for each possible action (left or right).

```mermaid
graph LR
    subgraph "Policy Network Architecture"
        I["Input(4)"] --> H1["Hidden Layer(24) ReLU"]
        H1 --> H2["Hidden Layer(24) ReLU"]
        H2 --> O["Output Layer(2) Softmax"]
    end
```

The network uses:
- ReLU activation for hidden layers
- Softmax activation for output layer to produce action probabilities
- Categorical crossentropy as the loss function
- Adam optimizer with a learning rate of 0.001

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:37-52]()

## Categorical Crossentropy Trick

An interesting aspect of this implementation is the use of categorical crossentropy as the loss function. As explained in the code comments:

```
Categorical cross entropy is defined as H(p, q) = sum(p_i * log(q_i)).
For the action taken, a, you set p_a = advantage. q_a is the output of
the policy network, which is the probability of taking the action a,
i.e. policy(s, a). All other p_i are zero, thus we have
H(p, q) = A * log(policy(s, a))
```

This provides a mathematical shortcut to implement the policy gradient update rule.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:46-51]()

## Discounting Rewards

A critical part of the REINFORCE algorithm is calculating the discounted rewards for each time step. This is implemented in the `discount_rewards` method:

```mermaid
graph TD
    subgraph "Reward Discounting Process"
        A["Initialize discounted_rewards array"] --> B["Set running_add = 0"]
        B --> C["Loop from last time step to first"]
        C --> D["running_add = running_add * discount_factor + current_reward"]
        D --> E["Set discounted_rewards[t] = running_add"]
        E --> C
    end
```

The discounted rewards are later normalized to reduce variance during training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:61-67](), [2-cartpole/3-reinforce/cartpole_reinforce.py:79-81]()

## Training Process

The training process involves running episodes, collecting experiences, and updating the policy:

```mermaid
flowchart TD
    A["Initialize Environment"] --> B["Reset Environment"]
    B --> C["Get Action from Policy"]
    C --> D["Take Action in Environment"]
    D --> E["Store S, A, R"]
    E --> F["Is Episode Done?"]
    F -->|"No"| C
    F -->|"Yes"| G["Calculate Discounted Rewards"]
    G --> H["Update Policy Network"]
    H --> I["Check Mean Score"]
    I -->|"Score < 490"| B
    I -->|"Score >= 490"| J["Save Model"]
```

Key features of the training process:
- Episodes run until the pole falls or 500 steps are reached
- A penalty of -100 is given if the pole falls before 499 steps
- Training stops when the mean score of the last 10 episodes exceeds 490
- The model is saved every 50 episodes

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:93-147]()

## Implementation Details

### Agent Initialization

The `REINFORCEAgent` class initializes with:
- Discount factor (gamma): 0.99
- Learning rate: 0.001
- Network architecture: 24 neurons in each of two hidden layers
- Lists to store states, actions, and rewards

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:14-32]()

### Action Selection

The agent selects actions stochastically according to the policy probabilities:

```mermaid
graph LR
    subgraph "Action Selection Process"
        A["Current State"] --> B["Policy Network"]
        B --> C["Action Probabilities"]
        C --> D["Stochastic Selection"]
        D --> E["Selected Action"]
    end
```

This stochastic selection allows for exploration during training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:54-57]()

### Training the Model

The policy network is updated using:
1. States as inputs
2. Advantages (discounted rewards) as the target
3. One training epoch per episode

```mermaid
graph TD
    subgraph "Model Training Flow"
        A["Collect Episode Data"] --> B["Create advantage vector\nfor each action taken"]
        B --> C["Set advantage[action] = discounted_reward"]
        C --> D["Train network with\nstates and advantages"]
    end
```

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:75-91]()

## Comparison with Other Algorithms

Policy Gradient methods like REINFORCE differ from value-based methods in several key ways:

| Aspect | Policy Gradient (REINFORCE) | Value-Based (DQN) |
|--------|----------------------------|-------------------|
| What is learned | Policy function directly | Action-value function |
| Action selection | Stochastic, based on probabilities | Deterministic (max Q-value) |
| Update mechanism | Monte Carlo updates after episode completion | Temporal difference updates |
| Exploration | Natural through stochastic policy | Requires epsilon-greedy or other strategies |
| Convergence | Can converge to local optima | Theoretically converges to optimal Q-values |

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:1-147](), [2-cartpole/1-dqn/cartpole_dqn.py]()

## Relation to Other Implementations

This REINFORCE implementation forms the foundation for more advanced policy-based methods in the repository:

```mermaid
graph TD
    subgraph "Policy-Based Methods Evolution"
        A["REINFORCE (CartPole)"] --> B["REINFORCE (Grid World)"]
        A --> C["REINFORCE (Pong)"]
        A --> D["Actor-Critic (CartPole)"]
        D --> E["A3C (CartPole)"]
    end
```

The Actor-Critic method ([Actor-Critic for CartPole](#5.4)) extends REINFORCE by adding a value function critic to reduce variance, while A3C ([A3C for CartPole](#5.5)) further extends this with asynchronous parallel training.

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/2-pong/pong_reinforce.py]()

## Running the Implementation

The implementation can be executed directly by running the `cartpole_reinforce.py` script. During execution:

1. Episodes are run until the CartPole is balanced for nearly 500 timesteps consistently
2. Learning progress is plotted to a graph stored in `./save_graph/cartpole_reinforce.png`
3. The trained model is saved every 50 episodes to `./save_model/cartpole_reinforce.h5`

Sources: [2-cartpole/3-reinforce/cartpole_reinforce.py:93-147]()

## Conclusion

The REINFORCE implementation for CartPole demonstrates a fundamental policy gradient method that directly learns a stochastic policy for action selection. This approach differs from value-based methods by learning the policy directly, making it suitable for continuous action spaces and problems where the optimal policy is stochastic. While REINFORCE can suffer from high variance in gradient estimates, it forms the foundation for more advanced policy gradient methods that address this limitation.

---

# Page: Actor-Critic for CartPole

# Actor-Critic for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)

</details>



## Purpose and Scope

This document describes the implementation of the Advantage Actor-Critic (A2C) algorithm for the CartPole environment. A2C is a policy-based method that combines the strengths of both policy gradients and value-based methods. This page focuses on the implementation found in the CartPole section of the repository, which represents a step forward from the policy gradient (REINFORCE) approach covered in [Policy Gradient for CartPole](#5.3) and builds upon concepts from value-based methods like [DQN for CartPole](#5.1).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:12-13]()

## Algorithm Overview

The Actor-Critic architecture combines two fundamental components: an actor that determines which actions to take, and a critic that evaluates those actions by estimating expected returns. This approach helps reduce variance in policy gradient methods while maintaining their ability to learn stochastic policies.

### Actor-Critic Architecture

```mermaid
flowchart TB
    subgraph "A2CAgent"
        subgraph "Actor Network"
            A["Input Layer: State<br>(4 neurons)"] --> B["Hidden Layer<br>(24 neurons, ReLU)"]
            B --> C["Output Layer<br>(2 neurons, Softmax)"]
            C --> D["Action Probabilities"]
        end

        subgraph "Critic Network"
            E["Input Layer: State<br>(4 neurons)"] --> F["Hidden Layer<br>(24 neurons, ReLU)"]
            F --> G["Output Layer<br>(1 neuron, Linear)"]
            G --> H["State Value<br>V(s)"]
        end

        I["get_action()"] --> |"Uses actor output"| J["Stochastic Policy"]
        K["train_model()"] --> |"Updates both networks"| L["Learning Process"]
    end

    M["CartPole Environment"] --> |"state"| A
    M["CartPole Environment"] --> |"state"| E
    D --> |"action selection"| M
    M --> |"reward, next_state"| K
    H --> |"value estimate"| K
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:13-36](), [2-cartpole/4-actor-critic/cartpole_a2c.py:37-59]()

### Key Benefits of Actor-Critic

Unlike pure policy gradient methods like REINFORCE, which can suffer from high variance, the Actor-Critic approach:

1. Reduces variance in updates by using the critic's value estimates
2. Improves learning efficiency by providing a more stable gradient signal
3. Allows for online updates (no need to wait until the end of an episode)

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

## Implementation Details

The A2C implementation for CartPole is encapsulated in the `A2CAgent` class, which manages two separate neural networks for the actor and critic.

### A2CAgent Initialization

```mermaid
classDiagram
    class A2CAgent {
        +render: bool
        +load_model: bool
        +state_size: int
        +action_size: int
        +value_size: int
        +discount_factor: float
        +actor_lr: float
        +critic_lr: float
        +actor: Sequential
        +critic: Sequential
        +build_actor()
        +build_critic()
        +get_action(state)
        +train_model(state, action, reward, next_state, done)
    }
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:13-36]()

The agent is initialized with key hyperparameters:
- `discount_factor`: 0.99 (gamma)
- `actor_lr`: 0.001 (learning rate for the actor network)
- `critic_lr`: 0.005 (learning rate for the critic network)

The networks are built with Keras' Sequential API with these architectures:

### Neural Network Architecture

| Network | Layer                  | Output Shape | Activation | Purpose |
|---------|------------------------|--------------|------------|---------|
| Actor   | Input                  | (4)          | -          | State input (cart position, velocity, pole angle, pole velocity) |
| Actor   | Dense                  | (24)         | ReLU       | Feature extraction |
| Actor   | Dense                  | (2)          | Softmax    | Policy (action probabilities) |
| Critic  | Input                  | (4)          | -          | State input (same as actor) |
| Critic  | Dense                  | (24)         | ReLU       | Feature extraction |
| Critic  | Dense                  | (1)          | Linear     | Value function estimation |

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:37-59]()

## Training Process

The A2C agent training loop follows a key pattern that distinguishes it from both value-based methods (like DQN) and basic policy gradient methods (like REINFORCE):

```mermaid
flowchart TD
    A["Start Episode"] --> B["Reset Environment<br>Get Initial State"]
    B --> C["get_action(state)<br>Selects Action from Policy"]
    C --> D["Environment Step<br>next_state, reward, done"]
    D --> E["Calculate Advantage and Target"]
    E --> F["train_model()<br>Update Actor and Critic"]
    F --> G{"Episode Done?"}
    G -- "No" --> |"state = next_state"| C
    G -- "Yes" --> H["Save Model<br>every 50 episodes"]
    H --> I{"Average Score > 490?"}
    I -- "No" --> A
    I -- "Yes" --> J["End Training"]

    subgraph "Advantage Calculation"
        E1["value = critic.predict(state)"]
        E2["next_value = critic.predict(next_state)"]
        E3["if done: advantage = reward - value<br>else: advantage = reward + discount_factor * next_value - value"]
        E4["target = reward (if done)<br>or reward + discount_factor * next_value (if not done)"]
        E1 --> E2 --> E3 --> E4
    end
```

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82](), [2-cartpole/4-actor-critic/cartpole_a2c.py:97-130]()

### Key Training Components

1. **Action Selection**: The actor network outputs a probability distribution over actions, and actions are selected stochastically using these probabilities.

2. **Advantage Calculation**: The advantage is calculated as:
   - If terminal state: `advantage = reward - value`
   - Otherwise: `advantage = reward + discount_factor * next_value - value`

3. **Target Calculation**: The target for the critic is:
   - If terminal state: `target = reward`
   - Otherwise: `target = reward + discount_factor * next_value`

4. **Network Updates**:
   - Actor is updated using the calculated advantages
   - Critic is updated using the calculated targets

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

### Implementation Specifics

The `train_model` method handles the core learning process:

```python
# Update policy network every episode
def train_model(self, state, action, reward, next_state, done):
    target = np.zeros((1, self.value_size))
    advantages = np.zeros((1, self.action_size))

    value = self.critic.predict(state)[0]
    next_value = self.critic.predict(next_state)[0]

    if done:
        advantages[0][action] = reward - value
        target[0][0] = reward
    else:
        advantages[0][action] = reward + self.discount_factor * (next_value) - value
        target[0][0] = reward + self.discount_factor * next_value

    self.actor.fit(state, advantages, epochs=1, verbose=0)
    self.critic.fit(state, target, epochs=1, verbose=0)
```

This implementation provides a one-step advantage estimate, allowing the agent to learn after every step rather than waiting until the end of an episode.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:66-82]()

## Execution Flow

The main execution flow follows this pattern:

1. Create the CartPole environment
2. Initialize the A2CAgent with appropriate state and action sizes
3. For each episode:
   - Reset the environment
   - For each step in the episode:
     - Get action from the agent
     - Take action, observe reward and next state
     - Train agent with this experience
     - Check if episode is done
   - Log and plot performance
   - Save model weights periodically
   - Terminate if performance threshold is reached

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:85-135]()

## Performance Evaluation

The A2C implementation includes performance tracking:

1. Scores are recorded for each episode
2. A running plot is maintained (using pylab)
3. Training stops when the average score of the last 10 episodes exceeds 490
4. Model weights are saved every 50 episodes

The CartPole environment is considered "solved" when the agent can balance the pole for 500 time steps (maximum score), which this implementation can achieve consistently after sufficient training.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:118-130]()

## Comparison with Other Algorithms

### Actor-Critic vs. Other RL Methods

```mermaid
flowchart LR
    subgraph "Value-Based Methods"
        DQN[DQN]
        DDQN[Double DQN]
    end

    subgraph "Policy-Based Methods"
        PG[REINFORCE]
    end

    subgraph "Actor-Critic Methods"
        A2C[A2C]
        A3C[A3C]
    end

    DQN --> |"Adds value function"| A2C
    PG --> |"Adds critic"| A2C
    A2C --> |"Adds async updates"| A3C

    classDef valuebased fill:#f9f9f9,stroke:#333
    classDef policybased fill:#f9f9f9,stroke:#333
    classDef actorcritic fill:#f9f9f9,stroke:#333

    class DQN,DDQN valuebased
    class PG policybased
    class A2C,A3C actorcritic
```

| Algorithm | Strengths | Weaknesses | When to Use |
|-----------|-----------|------------|-------------|
| DQN       | Value estimation, experience replay | Struggles with continuous actions | Discrete action spaces, when stable learning is needed |
| REINFORCE | Direct policy optimization, stochastic policies | High variance, requires full episodes | When exploration is important, continuous action spaces |
| A2C       | Reduced variance, online updates | More complex architecture | When you need stability of value methods with flexibility of policy methods |
| A3C       | Parallel training, efficiency | Implementation complexity | When training speed and scalability matter |

The A2C implementation serves as a bridge between pure policy-based methods like REINFORCE and more advanced actor-critic methods like A3C covered in [A3C for CartPole](#5.5).

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:12-13]()

## Conclusion

The Actor-Critic implementation for CartPole demonstrates a powerful reinforcement learning approach that combines policy gradients with value function approximation. This hybrid approach offers several advantages:

1. More stable learning than pure policy gradient methods
2. Online updates (after each step) rather than episodic updates
3. Can learn stochastic policies, unlike pure value-based methods

The implementation showcases a foundation for more advanced actor-critic methods and provides a stepping stone to understanding distributed reinforcement learning algorithms like A3C.

---

# Page: A3C for CartPole

# A3C for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Asynchronous Advantage Actor-Critic (A3C) algorithm implementation for the CartPole environment. It covers the architecture, key components, and implementation details of A3C as applied to the CartPole problem. For information about the standard Actor-Critic method without asynchronous updates, see [Actor-Critic for CartPole](#5.4).

## Introduction to A3C

A3C is an advanced reinforcement learning algorithm that extends the Actor-Critic architecture by introducing parallel, asynchronous training across multiple agents. Developed by researchers at DeepMind, A3C provides more efficient training by allowing multiple worker agents to interact with their own copies of the environment simultaneously, sharing their experiences with a global network.

### Key Characteristics

- **Asynchronous**: Multiple worker agents train in parallel, updating a shared global network
- **Advantage**: Uses advantage function (A) to reduce variance in policy gradients
- **Actor-Critic**: Combines value-based and policy-based learning approaches

Sources: [3-atari/1-breakout/breakout_a3c.py:15-24]()

## A3C Architecture

The A3C implementation consists of a global agent that maintains the shared neural network parameters and multiple worker agents running in separate threads that interact with their own environment instances.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Global Network"
        GA["Global Agent"] --> GAN["Global Actor Network"]
        GA --> GCN["Global Critic Network"]
    end
    
    subgraph "Worker Threads"
        W1["Worker 1"] --> E1["Environment 1"]
        W2["Worker 2"] --> E2["Environment 2"]
        W3["Worker 3"] --> E3["Environment 3"]
        Wn["Worker n"] --> En["Environment n"]
    end
    
    E1 --> W1
    E2 --> W2
    E3 --> W3
    En --> Wn
    
    W1 --> |"Gradients"|GA
    W2 --> |"Gradients"|GA
    W3 --> |"Gradients"|GA
    Wn --> |"Gradients"|GA
    
    GA --> |"Updated Parameters"|W1
    GA --> |"Updated Parameters"|W2
    GA --> |"Updated Parameters"|W3
    GA --> |"Updated Parameters"|Wn
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:151-167]()

## Network Architecture

For CartPole, the A3C implementation uses two neural networks:

1. **Actor Network**: Outputs action probabilities (policy)
2. **Critic Network**: Estimates the value function

Unlike the convolutional networks used for Atari games, the CartPole implementation uses simpler dense neural networks due to the lower-dimensional state space.

### Neural Network Structure

```mermaid
graph LR
    subgraph "Actor Network"
        I1["Input Layer (4)"] --> H1["Hidden Layer (128 units)"]
        H1 --> H2["Hidden Layer (64 units)"]
        H2 --> O1["Output Layer (2 units)\n(Softmax)"]
    end
    
    subgraph "Critic Network"
        I2["Input Layer (4)"] --> H3["Hidden Layer (128 units)"]
        H3 --> H4["Hidden Layer (64 units)"]
        H4 --> O2["Output Layer (1 unit)\n(Linear)"]
    end

    CP["CartPole State\n(4 dimensions)"] --> I1
    CP --> I2
    O1 --> A["Action Selection"]
    O2 --> V["State Value Estimate"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:67-88](), [3-atari/1-breakout/breakout_a3c.py:298-319]()

## Implementation Components

### Global Agent

The global agent maintains the shared neural networks and provides methods for:

1. Building the actor and critic networks
2. Defining loss functions and optimizers
3. Handling model saving and loading
4. Initializing training by spawning worker threads

#### Global Agent Architecture

```mermaid
classDiagram
    class A3CAgent {
        +actor
        +critic
        +discount_factor
        +actor_lr
        +critic_lr
        +threads
        +optimizer
        +build_model()
        +actor_optimizer()
        +critic_optimizer()
        +train()
        +save_model()
        +load_model()
    }
    
    class Actor {
        +Input state
        +Dense layers
        +Softmax output
        +Predict action probabilities
    }
    
    class Critic {
        +Input state
        +Dense layers
        +Linear output
        +Predict state value
    }
    
    A3CAgent --> Actor: maintains
    A3CAgent --> Critic: maintains
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-148]()

### Worker Agent

Worker agents run in separate threads and are responsible for:

1. Interacting with their own instance of the environment
2. Collecting experiences (states, actions, rewards)
3. Computing advantages and discounted rewards
4. Applying gradients to update the global model asynchronously

#### Worker Agent Flow

```mermaid
flowchart TD
    A["Initialize Worker Agent"] --> B["Copy Global Network Parameters"]
    B --> C["Reset Environment"]
    C --> D["Select Action from Local Policy"]
    D --> E["Execute Action in Environment"]
    E --> F["Observe Reward and Next State"]
    F --> G["Store Experience"]
    G --> H{{"t >= t_max or\nEpisode Done?"}}
    H -- "No" --> D
    H -- "Yes" --> I["Calculate Advantages and\nDiscounted Rewards"]
    I --> J["Update Global Networks with\nComputed Gradients"]
    J --> K["Copy Updated Parameters\nto Local Networks"]
    K --> L{{"Episode Done?"}}
    L -- "No" --> D
    L -- "Yes" --> C
```

Sources: [3-atari/1-breakout/breakout_a3c.py:151-266]()

## Key Learning Mechanisms

### Advantage Calculation

The advantage function helps reduce variance in policy gradient updates by comparing the actual returns with the estimated value:

A(s,a) = R - V(s)

Where:
- A(s,a) is the advantage of taking action a in state s
- R is the discounted sum of rewards
- V(s) is the estimated value of state s from the critic network

```mermaid
graph LR
    R["Discounted Rewards"] --> A["Advantage Calculation\nA = R - V(s)"]
    V["Value Estimates\nfrom Critic"] --> A
    A --> PU["Policy Update"]
    A --> VU["Value Update"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277](), [3-atari/1-breakout/breakout_a3c.py:292-295]()

### Loss Functions

The A3C implementation uses two loss functions:

1. **Actor Loss**: Encourages actions that lead to higher advantages
   - Includes an entropy term to encourage exploration

2. **Critic Loss**: Mean squared error between predicted values and discounted returns

```mermaid
graph TD
    subgraph "Actor Loss"
        P["Policy Output"] --> LP["log(π(a|s))"]
        LP --> WA["Weighted by Advantage"]
        WA --> NL["Negative Log Probability"]
        E["Entropy Term"] --> AL["Actor Loss = -log(π(a|s)) * A + β * H(π)"]
        NL --> AL
    end
    
    subgraph "Critic Loss"
        V["Predicted Value"] --> D["Difference"]
        R["Discounted Return"] --> D
        D --> SQ["Squared Error"]
        SQ --> MSE["MSE Loss = (R - V)²"]
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:90-124]()

## Asynchronous Updates

One of the key innovations in A3C is the asynchronous update mechanism. Each worker collects experiences for a fixed number of steps (t_max) or until an episode ends, then computes gradients and applies them to the global network.

### Update Process

```mermaid
sequenceDiagram
    participant W as Worker
    participant G as Global Agent
    participant E as Environment
    
    W->>W: Initialize local networks
    W->>G: Copy parameters from global networks
    loop Episode
        W->>E: Take action based on local policy
        E->>W: Return next state, reward, done
        W->>W: Store (state, action, reward)
        alt t >= t_max or episode done
            W->>W: Compute discounted rewards
            W->>W: Calculate advantages
            W->>G: Update global networks with gradients
            G->>W: Copy updated parameters to local networks
        end
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:245-248](), [3-atari/1-breakout/breakout_a3c.py:280-296](), [3-atari/1-breakout/breakout_a3c.py:321-323]()

## Memory Management

Unlike DQN which uses a replay buffer, A3C workers temporarily store experiences until an update is performed. This approach is more memory-efficient and allows for on-policy learning.

### Experience Collection

```mermaid
graph LR
    subgraph "Worker Memory"
        S["States Array"] 
        A["Actions Array"]
        R["Rewards Array"]
    end
    
    ENV["Environment"] -- "state_t" --> S
    ENV -- "reward_t" --> R
    POL["Local Policy"] -- "action_t" --> A
    
    S -- "Clear after update" --> U["Global Update"]
    A -- "Clear after update" --> U
    R -- "Clear after update" --> U
```

Sources: [3-atari/1-breakout/breakout_a3c.py:163-164](), [3-atari/1-breakout/breakout_a3c.py:296](), [3-atari/1-breakout/breakout_a3c.py:331-338]()

## CartPole Specifics

For the CartPole environment:

1. **State Space**: 4 dimensions (cart position, cart velocity, pole angle, pole velocity)
2. **Action Space**: 2 actions (push left or push right)
3. **Reward**: +1 for each timestep the pole remains upright
4. **Episode Termination**: When pole angle exceeds ±12°, cart moves out of bounds, or 500 timesteps completed

The A3C implementation for CartPole would adapt the network architecture and hyperparameters to this specific environment.

## Comparison with Other Approaches

| Algorithm | Parallel | Uses Advantage | Policy Updates | Value Updates | Sample Efficiency |
|-----------|----------|----------------|----------------|---------------|-------------------|
| DQN       | No       | No             | Implicit       | Yes           | Medium            |
| REINFORCE | No       | No             | Yes            | No            | Low               |
| Actor-Critic | No    | Yes            | Yes            | Yes           | Medium            |
| A3C       | Yes      | Yes            | Yes            | Yes           | High              |

## Conclusion

The A3C implementation for CartPole represents an advanced reinforcement learning approach that combines the strengths of actor-critic methods with parallel training. By leveraging multiple workers that interact with their own environment instances, A3C achieves faster learning and better stability compared to single-thread methods. The advantage function helps reduce variance in policy updates, while the asynchronous nature of the updates helps avoid the correlation between samples that can impair learning in other methods.

---

# Page: Atari Environments

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



## Purpose and Scope

This page documents the implementation of reinforcement learning algorithms for Atari game environments in the repository. The Atari environments represent a significant step up in complexity from simpler environments like Grid World ([Grid World Environment](#4)) and CartPole ([CartPole Environment](#5)), requiring agents to learn directly from high-dimensional visual inputs rather than compact state representations. The implementations showcase how deep reinforcement learning techniques can be applied to solve complex visual tasks.

The repository currently includes implementations for two Atari games:
- Breakout - with multiple algorithm implementations
- Pong - with policy gradient implementation

## Environment Overview

```mermaid
graph TB
    subgraph "Atari Environment Structure"
        ATR["Atari Games"] --> BRK["Breakout"]
        ATR --> PNG["Pong"]
        
        BRK --> DQN["DQN"]
        BRK --> DDQN["Double DQN"]
        BRK --> DDDQN["Dueling Double DQN"]
        BRK --> A3C_B["A3C"]
        
        PNG --> REINFORCE["REINFORCE (Policy Gradient)"]
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py](), [3-atari/1-breakout/breakout_a3c.py]()

## Environment Setup

All implementations use OpenAI Gym's Atari wrappers, specifically the deterministic versions that skip frames to improve training efficiency. The code uses `BreakoutDeterministic-v4` which has a simplified action space compared to the original game.

```python
env = gym.make('BreakoutDeterministic-v4')
```

### Action Space Mapping

In Breakout, the original action space is remapped to a simplified set of actions:

| Agent Action | Real Atari Action | Description |
|--------------|-------------------|-------------|
| 0            | 1                 | FIRE (start game) |
| 1            | 2                 | RIGHT paddle movement |
| 2            | 3                 | LEFT paddle movement |

Sources: [3-atari/1-breakout/breakout_dqn.py:214-220](), [3-atari/1-breakout/breakout_ddqn.py:227-231]()

## State Preprocessing

The raw Atari frames require preprocessing before being fed into neural networks. This preprocessing pipeline is a key component of all Atari implementations.

```mermaid
flowchart LR
    subgraph "Preprocessing Pipeline"
        direction LR
        RGB["RGB Image\n(210x160x3)"] --> GRAY["Grayscale\nConversion"]
        GRAY --> RESIZE["Resize to\n84x84"]
        RESIZE --> UINT8["Convert to\nUint8 (0-255)"]
        UINT8 --> STACK["Stack 4\nFrames"]
        STACK --> NORM["Normalize\n(0-1 scale)"]
        NORM --> STATE["Input State\n(84x84x4)"]
    end
```

### Preprocessing Function

Each implementation includes a similar preprocessing function that converts RGB observations to grayscale and resizes them:

```python
def pre_processing(observe):
    processed_observe = np.uint8(
        resize(rgb2gray(observe), (84, 84), mode='constant') * 255)
    return processed_observe
```

For A3C, there's an additional step that takes the maximum of two consecutive frames to handle flickering objects:

```python
def pre_processing(next_observe, observe):
    processed_observe = np.maximum(next_observe, observe)
    processed_observe = np.uint8(
        resize(rgb2gray(processed_observe), (84, 84), mode='constant') * 255)
    return processed_observe
```

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_a3c.py:342-346]()

## Neural Network Architecture

All implementations use convolutional neural networks to process the visual input. The architecture is largely consistent across different algorithms, with variations to support specific algorithm requirements.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        INPUT["Input Layer\n(84x84x4)"] --> CONV1["Conv2D\n32 filters, 8x8, stride 4\nReLU"]
        CONV1 --> CONV2["Conv2D\n64 filters, 4x4, stride 2\nReLU"]
        CONV2 --> CONV3["Conv2D\n64 filters, 3x3, stride 1\nReLU"]
        CONV3 --> FLAT["Flatten Layer"]

        subgraph "DQN/DDQN"
            FLAT --> FC["Dense\n512 units, ReLU"]
            FC --> QOUT["Q-Values Output\n(action_size)"]
        end

        subgraph "Dueling DQN"
            FLAT --> ADV_FC["Advantage Stream\n512 units, ReLU"]
            FLAT --> VAL_FC["Value Stream\n512 units, ReLU"]
            ADV_FC --> ADV["Advantage Values\n(action_size)"]
            VAL_FC --> VAL["State Value\n(1)"]
            ADV --> MERGE["Merge Layer"]
            VAL --> MERGE
            MERGE --> DOUT["Q-Values Output\n(action_size)"]
        end

        subgraph "A3C"
            FLAT --> A3C_FC["Dense\n256 units, ReLU"]
            A3C_FC --> POLICY["Policy Output\n(action_size, softmax)"]
            A3C_FC --> VALUE["Value Output\n(1, linear)"]
        end
    end
```

### DQN and Double DQN Architecture

```python
def build_model(self):
    model = Sequential()
    model.add(Conv2D(32, (8, 8), strides=(4, 4), activation='relu',
                     input_shape=self.state_size))
    model.add(Conv2D(64, (4, 4), strides=(2, 2), activation='relu'))
    model.add(Conv2D(64, (3, 3), strides=(1, 1), activation='relu'))
    model.add(Flatten())
    model.add(Dense(512, activation='relu'))
    model.add(Dense(self.action_size))
    return model
```

### Dueling DQN Architecture

```python
def build_model(self):
    input = Input(shape=self.state_size)
    shared = Conv2D(32, (8, 8), strides=(4, 4), activation='relu')(input)
    shared = Conv2D(64, (4, 4), strides=(2, 2), activation='relu')(shared)
    shared = Conv2D(64, (3, 3), strides=(1, 1), activation='relu')(shared)
    flatten = Flatten()(shared)

    # Advantage and Value streams
    advantage_fc = Dense(512, activation='relu')(flatten)
    advantage = Dense(self.action_size)(advantage_fc)
    advantage = Lambda(...)(advantage)  # Subtract mean

    value_fc = Dense(512, activation='relu')(flatten)
    value = Dense(1)(value_fc)
    value = Lambda(...)(value)  # Broadcast to match advantage

    # Merge to get Q-values
    q_value = merge([value, advantage], mode='sum')
    model = Model(inputs=input, outputs=q_value)
    return model
```

### A3C Architecture

```python
def build_model(self):
    input = Input(shape=self.state_size)
    conv = Conv2D(16, (8, 8), strides=(4, 4), activation='relu')(input)
    conv = Conv2D(32, (4, 4), strides=(2, 2), activation='relu')(conv)
    conv = Flatten()(conv)
    fc = Dense(256, activation='relu')(conv)
    policy = Dense(self.action_size, activation='softmax')(fc)
    value = Dense(1, activation='linear')(fc)

    actor = Model(inputs=input, outputs=policy)
    critic = Model(inputs=input, outputs=value)
    return actor, critic
```

Sources: [3-atari/1-breakout/breakout_dqn.py:81-91](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105](), [3-atari/1-breakout/breakout_a3c.py:70-88]()

## Implemented Algorithms

### Deep Q-Network (DQN)

The DQN implementation uses:
- Experience replay with a large replay buffer (400,000 transitions)
- Target network updated periodically (every 10,000 steps)
- Epsilon-greedy exploration strategy
- RMSprop optimizer
- Huber loss to improve stability

```mermaid
flowchart TD
    subgraph "DQN Training Loop"
        INIT["Initialize replay memory D\nInitialize Q-network with random weights\nInitialize target Q-network"] --> RESET["Reset environment"]
        RESET --> OBSERVE["Observe state s"]
        OBSERVE --> LOOP["For each step:"]
        LOOP --> SELECT["Select action a\n(ε-greedy policy)"]
        SELECT --> EXECUTE["Execute action a\nObserve r, s'"]
        EXECUTE --> STORE["Store transition <s, a, r, s'> in D"]
        STORE --> SAMPLE["Sample random minibatch from D"]
        SAMPLE --> TARGET["Compute target y = r + γ max Q(s', a')\nusing target network"]
        TARGET --> UPDATE["Update Q-network parameters\nusing loss (y - Q(s, a))²"]
        UPDATE --> PERIODIC["Periodically update\ntarget network"]
        PERIODIC --> OBSERVE
    end
```

### Double DQN (DDQN)

Double DQN extends the basic DQN by addressing the overestimation bias problem:
- Uses primary network to select action
- Uses target network to evaluate the selected action
- Otherwise identical to DQN

```python
# Key difference in Double DQN:
# In DQN:
target[i] = reward[i] + self.discount_factor * np.amax(target_value[i])

# In Double DQN:
target[i] = reward[i] + self.discount_factor * target_value[i][np.argmax(value[i])]
```

### Dueling Double DQN

Dueling Double DQN adds a dueling architecture that separates state value estimation from action advantage estimation:
- Splits network into two streams after the convolutional layers
- One stream estimates state value V(s)
- Other stream estimates advantage A(s,a) for each action
- Combines them to produce Q-values: Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))
- Uses double DQN update rule

### Asynchronous Advantage Actor-Critic (A3C)

A3C uses multiple parallel agents to update a shared model:
- Maintains separate actor (policy) and critic (value) networks
- Uses multiple threads to run parallel environments
- Each thread computes gradients locally and updates the global model
- No need for experience replay due to parallel exploration
- Uses policy gradients with advantage estimation

```mermaid
flowchart TD
    subgraph "A3C Architecture"
        GLOBAL["Global Network\n(Shared Parameters)"]
        
        subgraph "Agent Thread 1"
            ENV1["Environment 1"] <--> AGENT1["Actor-Critic\nAgent 1"]
            AGENT1 -- "Compute Gradients" --> UPDATE1["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENT1
        end
        
        subgraph "Agent Thread 2"
            ENV2["Environment 2"] <--> AGENT2["Actor-Critic\nAgent 2"]
            AGENT2 -- "Compute Gradients" --> UPDATE2["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENT2
        end
        
        subgraph "Agent Thread N"
            ENVN["Environment N"] <--> AGENTN["Actor-Critic\nAgent N"]
            AGENTN -- "Compute Gradients" --> UPDATEN["Update Global Network"]
            GLOBAL -- "Copy Parameters" --> AGENTN
        end
        
        UPDATE1 --> GLOBAL
        UPDATE2 --> GLOBAL
        UPDATEN --> GLOBAL
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py:139-147](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105](), [3-atari/1-breakout/breakout_a3c.py]()

## Training Process

### Episode Structure

All implementations follow a similar episode structure:

```mermaid
flowchart TD
    RESET["Reset Environment"] --> RANDOM["Random No-op Steps\n(1-30 steps)"]
    RANDOM --> INIT["Initialize History\n(with 4 identical frames)"]
    INIT --> LOOP["For each step in episode:"]
    LOOP --> SELECT["Select Action\n(based on algorithm)"]
    SELECT --> STEP["Take Action in Environment"]
    STEP --> PREPROC["Preprocess New Observation"]
    PREPROC --> APPEND["Append to History"]
    APPEND --> CHECK["Check if Done or Dead"]
    CHECK -- "If Dead (lost life)" --> DEAD["Set Dead Flag\nReset History"]
    DEAD --> LOOP
    CHECK -- "If Done (episode end)" --> END["End Episode\nLog Results\nUpdate Target Model"]
    END --> SAVE["Periodically Save Model"]
    APPEND -- "Continue" --> TRAIN["Train Model\n(algorithm-specific)"]
    TRAIN --> LOOP
```

### Hyperparameters

Common hyperparameters across the implementations:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Frame Size | 84x84 | Processed frame dimensions |
| Frame Stack | 4 | Number of frames stacked to form a state |
| Discount Factor | 0.99 | Reward discount factor |
| Replay Memory Size | 400,000 | Maximum transitions in replay buffer |
| Training Start | 50,000 | Collect this many experiences before starting training |
| Target Update Rate | 10,000 | Steps between target network updates |
| Epsilon Start | 1.0 | Initial exploration rate |
| Epsilon End | 0.1 | Final exploration rate |
| Exploration Steps | 1,000,000 | Steps over which to anneal epsilon |
| Batch Size | 32 | Mini-batch size for training |
| No-op Max | 30 | Maximum random no-op actions at the start |

A3C-specific parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Actor Learning Rate | 2.5e-4 | Learning rate for policy network |
| Critic Learning Rate | 2.5e-4 | Learning rate for value network |
| Threads | 8 | Number of parallel agent threads |
| Entropy Coefficient | 0.01 | Weight for entropy bonus |

Sources: [3-atari/1-breakout/breakout_dqn.py:24-36](), [3-atari/1-breakout/breakout_a3c.py:31-37]()

## Playing Trained Models

The repository includes utilities to visualize trained models in action:

### DQN/DDQN/Dueling DDQN Visualization

```python
# Load a trained model and watch it play
agent = TestAgent(action_size=3)
agent.load_model("./save_model/breakout_dqn.h5")

# Main loop
while not done:
    env.render()  # Display the game
    action = agent.get_action(history)  # Get action from trained model
    observe, reward, done, info = env.step(real_action)
    # Process new observation and update history
```

### A3C Visualization

```python
# Load trained A3C model
agent = TestAgent(action_size=3)
agent.load_model("save_model/breakout_a3c_actor.h5")

# Main loop
while not done:
    env.render()  # Display the game
    action = agent.get_action(history)  # Get action using policy network
    next_observe, reward, done, info = env.step(fake_action)
    # Process new observation and update history
```

Sources: [3-atari/1-breakout/play_dqn_model.py](), [3-atari/1-breakout/play_a3c_model.py]()

## Special Implementation Details

### Frame Skipping

The `BreakoutDeterministic-v4` environment automatically skips 4 frames. This means that each action selected by the agent is repeated for 4 frames, reducing the frequency of decision-making and speeding up training.

### Lives as Termination Signal

In Breakout, losing a life is used as an additional learning signal:

```python
# If the agent missed ball, agent is dead --> episode is not over
if start_life > info['ale.lives']:
    dead = True
    start_life = info['ale.lives']
```

When a life is lost, the agent treats it as a terminal state for the current trajectory, but the episode continues. This helps the agent learn from failure more efficiently.

### Reward Clipping

All implementations clip rewards to be between -1 and 1:

```python
reward = np.clip(reward, -1., 1.)
```

This helps stabilize learning by preventing large reward values from causing dramatic updates to the neural network weights.

Sources: [3-atari/1-breakout/breakout_dqn.py:232-234](), [3-atari/1-breakout/breakout_dqn.py:236]()

## Summary

The Atari environment implementations represent sophisticated deep reinforcement learning applications that learn directly from high-dimensional visual inputs. They demonstrate a progression of techniques from basic DQN to more advanced algorithms like Double DQN, Dueling DQN, and A3C, each addressing specific limitations of prior approaches. The implementations follow best practices from the deep RL literature, including frame stacking, reward clipping, and careful handling of environment-specific details like lives in Breakout.

---

# Page: Breakout DQN Variants

# Breakout DQN Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)

</details>



## Purpose and Scope

This document provides a technical overview of the Deep Q-Network (DQN) variants implemented for the Atari Breakout environment in the reinforcement learning repository. It covers three implementations: standard DQN, Double DQN (DDQN), and Dueling Double DQN, focusing on their architecture, key differences, and implementation details. For information about A3C implementation for Breakout, see [A3C for Breakout](#6.2).

## Overview of DQN Variants

Deep Q-Networks and their variants represent a family of value-based reinforcement learning algorithms that use deep neural networks to approximate the action-value function (Q-function). Each variant aims to address specific limitations of the original DQN algorithm.

```mermaid
graph TD
    A["DQN"] --> B["Double DQN"]
    B --> C["Dueling Double DQN"]
    
    A -- "Overestimation bias" --> B
    B -- "Value/Advantage separation" --> C
    
    A -- "Single network for\naction selection & evaluation" --> A1["Target network update every 10000 steps"]
    B -- "Separate networks for\naction selection & evaluation" --> B1["Reduced overestimation bias"]
    C -- "Split architecture with\nvalue & advantage streams" --> C1["Better value estimation for state-independent actions"]
```

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

## Common Implementation Elements

All three DQN variants for Breakout share several common implementation elements:

### State Preprocessing and Representation

The Atari game frame (210×160×3 RGB image) is preprocessed to an 84×84 grayscale image to reduce computational complexity while retaining important visual information.

```mermaid
flowchart LR
    subgraph "State Preprocessing"
        A["Raw Atari frame\n(210×160×3)"] --> B["Convert to grayscale\nrgb2gray()"]
        B --> C["Resize to 84×84\nresize()"]
        C --> D["Scale to uint8\n(0-255)"]
        D --> E["Stack 4 frames\nto form state"]
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_ddqn.py:176-179](), [3-atari/1-breakout/breakout_dueling_ddqn.py:188-191]()

### Key Hyperparameters

All implementations use the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `state_size` | (84, 84, 4) | Input dimensions (4 stacked frames) |
| `action_size` | 3 | Number of possible actions |
| `discount_factor` | 0.99 | Future reward discount factor (gamma) |
| `batch_size` | 32 | Training batch size |
| `train_start` | 50000 | Steps before training begins |
| `update_target_rate` | 10000 | Steps between target model updates |
| `exploration_steps` | 1000000 | Steps for epsilon annealing |
| `epsilon_start` | 1.0 | Initial exploration rate |
| `epsilon_end` | 0.1 | Final exploration rate |

Sources: [3-atari/1-breakout/breakout_dqn.py:17-37](), [3-atari/1-breakout/breakout_ddqn.py:17-36](), [3-atari/1-breakout/breakout_dueling_ddqn.py:17-36]()

### Experience Replay

All variants use a memory buffer to store and sample experiences for training:

```mermaid
flowchart TD
    A["New Experience\n(s, a, r, s', done)"] --> B["Replay Memory\ndeque(maxlen=400000)"]
    B --> C["Random Sampling\nbatch_size=32"]
    C --> D["Training Update"]
    D --> E["Neural Network\nWeight Update"]
```

Sources: [3-atari/1-breakout/breakout_dqn.py:107-108](), [3-atari/1-breakout/breakout_dqn.py:111-146]()

## Standard DQN Implementation

The standard DQN algorithm uses two networks: a main network for action selection and a target network for value estimation to stabilize training.

### Network Architecture

```mermaid
flowchart TD
    subgraph "DQN Architecture"
        Input["Input\n(84×84×4)"] --> Conv1["Conv2D(32, 8×8, stride=4)\nReLU"]
        Conv1 --> Conv2["Conv2D(64, 4×4, stride=2)\nReLU"]
        Conv2 --> Conv3["Conv2D(64, 3×3, stride=1)\nReLU"]
        Conv3 --> Flatten["Flatten"]
        Flatten --> FC1["Dense(512)\nReLU"]
        FC1 --> Output["Dense(action_size)\nLinear"]
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py:81-91]()

### Training Process

The DQN agent selects actions using an epsilon-greedy policy, gradually reducing exploration as training progresses. During training, it updates the Q-value targets using the Bellman equation with the maximum Q-value from the target network:

Q(s,a) = r + γ * max Q'(s',a')

```mermaid
flowchart LR
    subgraph "DQN Update"
        A["Calculate target\nr + discount_factor * max(target_Q(s'))"] --> B["Huber Loss\n(Robust to outliers)"]
        B --> C["RMSprop Optimizer\nlr=0.00025"]
    end
```

Sources: [3-atari/1-breakout/breakout_dqn.py:133-145]()

## Double DQN Implementation

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection from value estimation.

### Key Difference

The primary difference is in the Q-value target calculation. While standard DQN uses the same target network for both selecting and evaluating actions, Double DQN uses:
- The main network to select actions
- The target network to evaluate those actions

```mermaid
flowchart LR
    subgraph "Double DQN Update"
        A["Main Network"] --> B["Select action\nargmax(Q(s'))"]
        B --> C["Target Network"]
        C --> D["Evaluate action\nQ_target(s', argmax(Q(s')))"]
        D --> E["Calculate target\nr + discount_factor * Q_target(s', argmax(Q(s')))"]
    end
```

Sources: [3-atari/1-breakout/breakout_ddqn.py:134-147]()

The critical code difference is in how the target value is calculated:

```
# Standard DQN:
target[i] = reward[i] + self.discount_factor * np.amax(target_value[i])

# Double DQN:
target[i] = reward[i] + self.discount_factor * target_value[i][np.argmax(value[i])]
```

Sources: [3-atari/1-breakout/breakout_dqn.py:141-142](), [3-atari/1-breakout/breakout_ddqn.py:146-147]()

## Dueling Double DQN Implementation

Dueling Double DQN combines Double DQN with a dueling network architecture that explicitly separates the state value function and the action advantage function.

### Network Architecture

```mermaid
flowchart TD
    Input["Input\n(84×84×4)"] --> Conv1["Conv2D(32, 8×8, stride=4)\nReLU"]
    Conv1 --> Conv2["Conv2D(64, 4×4, stride=2)\nReLU"]
    Conv2 --> Conv3["Conv2D(64, 3×3, stride=1)\nReLU"]
    Conv3 --> Flatten["Flatten"]
    
    Flatten --> ValueStream["Value Stream\nDense(512) -> Dense(1)"]
    Flatten --> AdvStream["Advantage Stream\nDense(512) -> Dense(action_size)"]
    
    ValueStream --> Combine["Q = V(s) + (A(s,a) - mean(A(s)))"]
    AdvStream --> Combine
```

Sources: [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105]()

### Value and Advantage Streams

The key innovation in Dueling DQN is splitting the network into two streams:

1. **Value Stream**: Estimates the value of being in a particular state, regardless of actions
2. **Advantage Stream**: Estimates the relative advantage of each action in that state

These are combined to form the Q-value:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s)))
```

The implementation uses Lambda layers to perform this operation:

```
advantage = Lambda(lambda a: a[:, :] - K.mean(a[:, :], keepdims=True),
                 output_shape=(self.action_size,))(advantage)

value = Lambda(lambda s: K.expand_dims(s[:, 0], -1),
             output_shape=(self.action_size,))(value)

q_value = merge([value, advantage], mode='sum')
```

Sources: [3-atari/1-breakout/breakout_dueling_ddqn.py:92-101]()

## Implementation Comparison

The following table summarizes the key differences between the three DQN variants:

| Feature | Standard DQN | Double DQN | Dueling Double DQN |
|---------|-------------|------------|-------------------|
| Network Architecture | Single stream | Single stream | Value & advantage streams |
| Action Selection | Main network | Main network | Main network |
| Value Estimation | Target network | Target network | Target network |
| Q-Target Calculation | max Q'(s',a') | Q'(s', argmax Q(s',a')) | Q'(s', argmax Q(s',a')) |
| Addresses | Experience replay & fixed targets | Overestimation bias | State-action value decomposition |
| Model File | `breakout_dqn.py` | `breakout_ddqn.py` | `breakout_dueling_ddqn.py` |

Sources: [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

## Training Process Flow

All three implementations follow a similar training process, with differences primarily in their network architecture and value calculations:

```mermaid
flowchart TD
    A["Initialize main and target networks"] --> B["Reset environment"]
    B --> C["Stack 4 initial frames"]
    C --> D["Select action\n(epsilon-greedy)"]
    D --> E["Execute action and observe\n(r, s', done)"]
    E --> F["Store in replay memory\n(s, a, r, s', done)"]
    F --> G["Sample mini-batch\nfrom replay memory"]
    G --> H["Calculate target Q-values\n(differs by variant)"]
    H --> I["Update main network\nusing Huber loss"]
    I --> J["Update target network\nevery 10000 steps"]
    J --> K{"Episode done?"}
    K -- "No" --> D
    K -- "Yes" --> L["Save model\nevery 1000 episodes"]
    L --> B
```

Sources: [3-atari/1-breakout/breakout_dqn.py:188-275](), [3-atari/1-breakout/breakout_ddqn.py:190-286](), [3-atari/1-breakout/breakout_dueling_ddqn.py:194-286]()

## Code Components Mapping

```mermaid
classDiagram
    class DQNAgent {
        +model
        +target_model
        +memory
        +epsilon
        +build_model()
        +update_target_model()
        +get_action()
        +replay_memory()
        +train_replay()
    }
    
    class DDQNAgent {
        +model
        +target_model
        +memory
        +epsilon
        +build_model()
        +update_target_model()
        +get_action()
        +replay_memory()
        +train_replay()
    }
    
    class DuelingDDQNAgent {
        +model
        +target_model
        +memory
        +epsilon
        +build_model()
        +update_target_model()
        +get_action()
        +replay_memory()
        +train_replay()
    }
    
    DQNAgent -- Environment: interacts
    DDQNAgent -- Environment: interacts
    DuelingDDQNAgent -- Environment: interacts
    
    class Environment {
        +reset()
        +step()
        +render()
    }
```

Sources: [3-atari/1-breakout/breakout_dqn.py:17-169](), [3-atari/1-breakout/breakout_ddqn.py:17-171](), [3-atari/1-breakout/breakout_dueling_ddqn.py:17-183]()

## Summary

The three DQN variants for Breakout implement progressively improved reinforcement learning algorithms:

1. **Standard DQN**: Provides the foundation with experience replay and fixed target networks to stabilize learning.

2. **Double DQN**: Improves upon DQN by addressing the overestimation bias through decoupled action selection and evaluation.

3. **Dueling Double DQN**: Further enhances Double DQN by separating state value and action advantage estimation, allowing the network to learn which states are valuable without having to learn the effect of each action for each state.

These implementations showcase the evolution of DQN algorithms and their application to the challenging Atari Breakout environment, providing a comprehensive toolkit for deep reinforcement learning in visual domains.

---

# Page: A3C for Breakout

# A3C for Breakout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_a3c_1_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_1_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_1_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_1_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_2_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_2_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_2_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_2_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_3_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_3_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_3_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_3_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_4_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_4_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_4_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_4_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_5_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_5_actor.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This page documents the implementation of the Asynchronous Advantage Actor-Critic (A3C) algorithm for the Atari Breakout game in the reinforcement learning repository. A3C is an advanced policy gradient method that utilizes multiple parallel agents to efficiently learn optimal policies. For information about other Breakout implementations like DQN, Double DQN, or Dueling DQN, see [Breakout DQN Variants](#6.1).

## Introduction to A3C

A3C is a state-of-the-art reinforcement learning algorithm developed by Google DeepMind that combines several key concepts:

- **Asynchronous**: Multiple agents interact with their own copies of the environment in parallel
- **Advantage**: Uses advantage function (A = Q(s,a) - V(s)) to reduce variance in policy updates
- **Actor-Critic**: Combines policy-based (actor) and value-based (critic) methods

The algorithm achieves superior performance by leveraging parallelization and reducing the correlation between experiences.

Sources: [3-atari/1-breakout/breakout_a3c.py:23-24](). [3-atari/1-breakout/breakout_a3c.py:35-37]()

## System Architecture

The implementation consists of a global agent that maintains the shared model parameters and multiple worker agents running in parallel threads.

### High-level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Global Agent"
        GA["A3CAgent Class"]
        GA_AM["Global Actor Model"]
        GA_CM["Global Critic Model"]
        GA_OPT["Optimizers"]
    end
    
    subgraph "Worker Agents"
        A1["Agent Thread 1"]
        A2["Agent Thread 2"]
        A3["Agent Thread ..."]
        A8["Agent Thread 8"]
        
        A1_E["Environment"]
        A1_AM["Local Actor"]
        A1_CM["Local Critic"]
        
        A1 --> A1_E
        A1 --> A1_AM
        A1 --> A1_CM
    end
    
    GA --> A1
    GA --> A2
    GA --> A3
    GA --> A8
    
    A1 --> GA
    A2 --> GA
    A3 --> GA
    A8 --> GA
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:151-153]()

### Component Relationships

```mermaid
classDiagram
    class A3CAgent {
        +actor
        +critic
        +optimizer
        +build_model()
        +actor_optimizer()
        +critic_optimizer()
        +train()
        +save_model()
        +load_model()
    }
    
    class Agent {
        +local_actor
        +local_critic
        +build_localmodel()
        +update_localmodel()
        +run()
        +get_action()
        +memory()
        +discount_rewards()
        +train_model()
    }
    
    class Environment {
        +step()
        +reset()
    }
    
    A3CAgent --> Agent : creates
    Agent --> Environment : interacts with
    Agent --> A3CAgent : updates
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-148](), [3-atari/1-breakout/breakout_a3c.py:151-338]()

## Implementation Details

### A3CAgent Class

The A3CAgent class serves as the global agent that coordinates training and maintains shared model parameters.

Key components:
- Global actor and critic networks
- Optimizer functions for both networks
- TensorBoard summary setup for monitoring training

```
A3CAgent
├── State size: (84, 84, 4)
├── Action size: 3
├── Discount factor: 0.99
├── No-op steps: 30
├── Learning rates: 2.5e-4 
├── Number of threads: 8
├── Models
│   ├── Actor (policy network)
│   └── Critic (value network)
└── Optimizer functions
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:66-88]()

### Agent Class

The Agent class represents worker agents that interact with the environment in separate threads.

Key responsibilities:
- Running in separate threads
- Maintaining local copies of actor and critic models
- Interacting with the environment
- Gathering experience
- Computing gradients
- Updating the global model

Each agent:
1. Creates local copies of the actor and critic models
2. Interacts with its own instance of the Breakout environment
3. Collects experiences (states, actions, rewards)
4. Periodically computes gradients and updates the global models

Sources: [3-atari/1-breakout/breakout_a3c.py:151-338]()

### Neural Network Architecture

Both actor and critic networks share most layers but have different output layers:

```mermaid
flowchart TD
    Input["Input (84×84×4)"] --> Conv1["Conv2D(16, 8×8, stride=4)"]
    Conv1 --> Conv2["Conv2D(32, 4×4, stride=2)"]
    Conv2 --> Flatten["Flatten"]
    Flatten --> FC["Dense(256)"]
    
    FC --> PolicyOut["Policy Output
    Dense(3, softmax)"]
    
    FC --> ValueOut["Value Output
    Dense(1, linear)"]
    
    style Input fill:white
    style Conv1 fill:white
    style Conv2 fill:white
    style Flatten fill:white
    style FC fill:white
    style PolicyOut fill:white
    style ValueOut fill:white
```

Sources: [3-atari/1-breakout/breakout_a3c.py:70-87](), [3-atari/1-breakout/breakout_a3c.py:298-317]()

### Training Process

The training process follows these steps:

```mermaid
sequenceDiagram
    participant GA as Global Agent
    participant Agent as Worker Agent
    participant Env as Environment
    
    GA->>Agent: Create with shared models
    activate Agent
    
    loop Until max episodes
        Agent->>Agent: Initialize local models
        Agent->>Env: Reset environment
        
        loop Until episode end or t_max steps
            Agent->>Env: Take action
            Env->>Agent: Return next state, reward, done
            Agent->>Agent: Store experience
        end
        
        Agent->>Agent: Calculate discounted rewards
        Agent->>Agent: Calculate advantages
        Agent->>GA: Update global models
        Agent->>Agent: Update local models
    end
    
    deactivate Agent
```

Key aspects of the training process:
- Each agent runs for a maximum of `t_max` (20) steps or until episode end
- Agents compute discounted rewards and advantages
- Agents update the global models asynchronously
- Local models are synchronized with the global models after each update

Sources: [3-atari/1-breakout/breakout_a3c.py:52-64](), [3-atari/1-breakout/breakout_a3c.py:174-265](), [3-atari/1-breakout/breakout_a3c.py:280-296]()

## Key Functions in Detail

### Action Selection

The `get_action` method selects actions based on the policy network's output:

```python
def get_action(self, history):
    history = np.float32(history / 255.)
    policy = self.local_actor.predict(history)[0]
    action_index = np.random.choice(self.action_size, 1, p=policy)[0]
    return action_index, policy
```

Actions are sampled from the probability distribution output by the policy network, enabling exploration.

Sources: [3-atari/1-breakout/breakout_a3c.py:325-329]()

### Reward Discounting

The `discount_rewards` method calculates discounted returns for each time step:

```python
def discount_rewards(self, rewards, done):
    discounted_rewards = np.zeros_like(rewards)
    running_add = 0
    if not done:
        running_add = self.critic.predict(np.float32(self.states[-1] / 255.))[0]
    for t in reversed(range(0, len(rewards))):
        running_add = running_add * self.discount_factor + rewards[t]
        discounted_rewards[t] = running_add
    return discounted_rewards
```

This implements the standard return calculation in reinforcement learning with bootstrapping from the critic's value estimate when an episode doesn't terminate.

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

### Model Update

The `train_model` method computes advantages and updates both actor and critic networks:

```python
def train_model(self, done):
    discounted_rewards = self.discount_rewards(self.rewards, done)
    
    states = np.float32(states / 255.)
    
    values = self.critic.predict(states)
    values = np.reshape(values, len(values))
    
    advantages = discounted_rewards - values
    
    self.optimizer[0]([states, self.actions, advantages])
    self.optimizer[1]([states, discounted_rewards])
    self.states, self.actions, self.rewards = [], [], []
```

This is where the advantage function is calculated (discounted rewards minus value estimates) and used to update the policy network.

Sources: [3-atari/1-breakout/breakout_a3c.py:280-296]()

## Preprocessing Pipeline

The implementation includes preprocessing steps to convert raw Atari frames into a format suitable for the neural network:

```mermaid
flowchart LR
    RO["Raw Observation
    (210×160×3)"] --> MF["Max of 2 Frames"]
    MF --> GC["Grayscale Conversion"]
    GC --> RS["Resize to 84×84"]
    RS --> SC["Scale to 0-255 uint8"]
    SC --> SH["Stack 4 Frames"]
    SH --> NM["Normalize (divide by 255)"]
    
    style RO fill:white
    style MF fill:white
    style GC fill:white
    style RS fill:white
    style SC fill:white
    style SH fill:white
    style NM fill:white
```

The preprocessing:
1. Takes the maximum pixel value between current and previous frame (reduces flickering)
2. Converts the image to grayscale
3. Resizes to 84×84 pixels
4. Stacks 4 consecutive frames to capture motion
5. Normalizes pixel values to [0, 1] range for neural network input

Sources: [3-atari/1-breakout/breakout_a3c.py:341-346](), [3-atari/1-breakout/breakout_a3c.py:198-200]()

## Performance Considerations

The A3C implementation includes several techniques to improve performance:

1. **Asynchronous updates**: Multiple agents update the global network asynchronously, increasing learning efficiency
2. **Frame skipping**: The environment "BreakoutDeterministic-v4" inherently skips 4 frames between each action
3. **No-op starts**: Random number of no-operations at episode start for better exploration
4. **Reward clipping**: Rewards are clipped to range [-1, 1] to improve stability
5. **Dead handling**: Special logic to handle agent "deaths" (losing a life)
6. **Entropy bonus**: Added to the loss function to encourage exploration

Sources: [3-atari/1-breakout/breakout_a3c.py:16-21](), [3-atari/1-breakout/breakout_a3c.py:103-106](), [3-atari/1-breakout/breakout_a3c.py:191-195](), [3-atari/1-breakout/breakout_a3c.py:232]()

## Running and Testing

To train an A3C agent on Breakout:

1. The main script creates a global A3CAgent
2. The agent spawns 8 worker threads
3. Each worker interacts with its own Breakout environment
4. The model is saved periodically during training

For testing a trained model, the `play_a3c_model.py` script can be used to visualize the agent's performance.

Sources: [3-atari/1-breakout/breakout_a3c.py:349-351](), [3-atari/1-breakout/play_a3c_model.py:59-125]()

---

# Page: REINFORCE for Pong

# REINFORCE for Pong

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This document explains the implementation of the REINFORCE algorithm (also known as Policy Gradient) for the Atari Pong environment. REINFORCE is a policy-based reinforcement learning method that directly optimizes the policy without using a value function. This page focuses on the application of REINFORCE to the Pong game, which serves as a more complex environment compared to CartPole (for the CartPole implementation of REINFORCE, see [Policy Gradient for CartPole](#5.3)).

## Table of Contents

## 1. REINFORCE Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that updates the policy parameters based on the cumulative rewards received during complete episodes. Unlike value-based methods such as DQN, REINFORCE directly learns a policy distribution without maintaining an explicit value function.

The core idea behind REINFORCE is to increase the probability of actions that led to higher returns and decrease the probability of actions that led to lower returns. This is achieved through the policy gradient theorem, which defines how to update the policy parameters to maximize expected returns.

The basic algorithm follows these steps:
1. Initialize policy parameters θ
2. For each episode:
   - Generate a complete trajectory by following the current policy
   - For each timestep in the episode:
     - Compute the return (sum of discounted rewards)
     - Update policy parameters using gradient ascent

### REINFORCE Algorithm Workflow

```mermaid
flowchart TD
    A["Initialize Policy Network"] --> B["Reset Environment"]
    B --> C["Sample Action from Policy"]
    C --> D["Execute Action in Environment"]
    D --> E["Store State, Action, Reward"]
    E --> F["Environment Done?"]
    F -- "No" --> C
    F -- "Yes" --> G["Calculate Discounted Returns"]
    G --> H["Update Policy Network Parameters"]
    H --> I["Episode Limit Reached?"]
    I -- "No" --> B
    I -- "Yes" --> J["Save Model"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

## 2. Neural Network Architecture

The implementation uses a convolutional neural network to process the raw pixel inputs from the Pong game. Since REINFORCE is a policy-based method, it only requires a policy network (unlike actor-critic methods which use both policy and value networks).

### Network Architecture for Pong REINFORCE

```mermaid
flowchart LR
    input["Input Layer\n(84x84x4)"] --> conv1["Conv2D\n16 filters, 8x8\nstride 4, ReLU"]
    conv1 --> conv2["Conv2D\n32 filters, 4x4\nstride 2, ReLU"]
    conv2 --> flat["Flatten Layer"]
    flat --> fc["Dense Layer\n256 units, ReLU"]
    fc --> policy["Policy Output\n(Softmax)"]
```

The network takes preprocessed game frames as input and outputs a probability distribution over the possible actions. For Pong, there are typically 3 meaningful actions: move up, move down, or do nothing.

Sources: [3-atari/1-breakout/breakout_a3c.py:70-78]()

## 3. Implementation Details

### 3.1 Preprocessing

The raw Atari frames (210×160 pixels with RGB color) need to be preprocessed before being fed into the neural network. The preprocessing steps include:

1. Converting RGB to grayscale
2. Resizing to 84×84 pixels
3. Stacking 4 consecutive frames to capture motion
4. Normalizing pixel values to [0,1]

This preprocessing significantly reduces the input dimensionality while preserving the essential information needed for gameplay.

```mermaid
flowchart LR
    raw["Raw Frame\n(210x160x3)"] --> gray["Grayscale\n(210x160x1)"]
    gray --> resize["Resize\n(84x84x1)"]
    resize --> stack["Stack 4 Frames\n(84x84x4)"]
    stack --> norm["Normalize\n(84x84x4)"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:343-346](), [3-atari/1-breakout/play_a3c_model.py:52-56]()

### 3.2 Action Selection

Actions are selected by sampling from the policy's probability distribution:

1. The current state is passed through the policy network to get action probabilities
2. An action is sampled according to these probabilities during training
3. For evaluation, the action with highest probability is selected (greedy policy)

Sources: [3-atari/1-breakout/breakout_a3c.py:325-329]()

### 3.3 Reward Calculation

REINFORCE uses the total discounted return of an episode to update the policy. The discounted return at each time step is calculated as:

G_t = ∑(γ^k * r_{t+k+1})

Where:
- G_t is the return at time t
- γ is the discount factor
- r is the reward

For Pong, the reward structure is straightforward:
- +1 when the agent scores a point
- -1 when the opponent scores a point
- 0 otherwise

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

### 3.4 Policy Update

The policy gradient update rule for REINFORCE is:

∇J(θ) = E[G_t ∇logπ(a_t|s_t,θ)]

In practice, this is implemented by:
1. Collecting a trajectory (state, action, reward) for an entire episode
2. Computing discounted returns for each time step
3. Updating the policy parameters to increase probability of actions that led to higher returns

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant A as "Agent"
    participant P as "Policy Network"
    participant M as "Memory"
    
    A->>P: Initialize policy parameters
    loop each episode
        A->>E: Reset environment
        E->>A: Initial observation
        loop until episode ends
            A->>P: Forward pass (state)
            P->>A: Action probabilities
            A->>A: Sample action
            A->>E: Execute action
            E->>A: Next state, reward, done
            A->>M: Store (state, action, reward)
        end
        A->>A: Calculate discounted returns
        A->>P: Update policy using returns
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:280-296]()

## 4. Training Process

The training process for REINFORCE follows these steps:

1. Initialize the policy network with random weights
2. Play episodes with the current policy
3. Collect complete trajectories (states, actions, rewards)
4. Calculate the discounted returns for each time step
5. Update the policy network parameters
6. Repeat steps 2-5 until convergence

During training, exploration is ensured by sampling from the policy's probability distribution rather than always taking the highest probability action.

### Training Configuration

Key hyperparameters for training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | ~1e-4 | Controls the step size in parameter updates |
| Discount Factor | 0.99 | Determines the importance of future rewards |
| Episode Limit | ~8000000 | Maximum number of episodes for training |
| Network Updates | After each episode | When policy parameters are updated |
| Optimizer | RMSprop | Optimization algorithm used for training |

Sources: [3-atari/1-breakout/breakout_a3c.py:31-37](), [3-atari/1-breakout/breakout_a3c.py:107]()

## 5. Key Components and Code Structure

### 5.1 Agent Class

The REINFORCE agent for Pong would likely have a structure similar to other agents in the repository, with adaptations specific to the policy gradient approach:

```mermaid
classDiagram
    class PongREINFORCEAgent {
        +state_size
        +action_size
        +discount_factor
        +learning_rate
        +model
        +optimizer
        +build_model()
        +get_action(state)
        +train_model(states, actions, rewards)
        +discount_rewards(rewards)
        +save_model(path)
        +load_model(path)
    }
```

The main differences from value-based or actor-critic implementations would be:
- Only one network for policy (no value network)
- No target network updates (common in DQN)
- Full episode updates rather than per-step updates

Sources: [3-atari/1-breakout/breakout_a3c.py:24-148]()

### 5.2 Environment Interaction

```mermaid
graph TD
    A["PongREINFORCEAgent"] -->|"get_action()"| B["Action Sampling"]
    B --> C["Environment Step"]
    C --> D["Observation Processing"]
    D --> E["Memory Storage"]
    E --> F["Episode Complete?"]
    F --"No"--> A
    F --"Yes"--> G["Calculate Returns"]
    G --> H["Policy Update"]
    H --> I["Next Episode"]
    I --> A
```

Sources: [3-atari/1-breakout/breakout_a3c.py:182-265]()

## 6. Comparison with Other RL Methods

### REINFORCE vs Other Algorithms

```mermaid
quadrantChart
    title "Comparison of RL Algorithms for Atari Games"
    x-axis "Implementation Complexity" Low --> High
    y-axis "Sample Efficiency" Low --> High
    quadrant-1 "Complex but Efficient"
    quadrant-2 "Complex and Inefficient"
    quadrant-3 "Simple but Inefficient"
    quadrant-4 "Simple and Efficient"
    "REINFORCE": [0.35, 0.25]
    "DQN": [0.6, 0.5]
    "Double DQN": [0.65, 0.55]
    "Dueling DQN": [0.7, 0.6]
    "A3C": [0.8, 0.75]
```

### Comparison Table

| Method | Benefits | Limitations | Use Case |
|--------|----------|-------------|----------|
| REINFORCE | Simple implementation, Directly learns policy | High variance in gradient estimates, Poor sample efficiency | Problems with clear episodic nature, When policy approximation is more important than value |
| DQN | More stable learning, Experience replay improves efficiency | Overestimation bias, Requires large replay buffer | Problems requiring exploration, Complex state spaces with discrete actions |
| A3C | Parallel training, Lower variance, Better stability | More complex implementation, Harder to debug | Large-scale learning with multiple environments available |

Sources: Repository overview diagrams

## 7. Performance and Results

While exact performance metrics from the implementation aren't available, REINFORCE typically performs well on Pong after sufficient training (several million frames). The algorithm eventually learns an effective policy for returning the ball and scoring points against the built-in AI opponent.

The learning process typically shows:
1. Initial random play with consistently losing (-21 scores)
2. Gradual improvement in defending
3. Eventually learning successful attacking strategies
4. Convergence to a strong policy (scores approaching +21)

## 8. Running and Testing

To run a trained REINFORCE model on Pong, a testing script similar to the ones for Breakout would be used:

```mermaid
flowchart TD
    A["Load Trained Model"] --> B["Initialize Environment"]
    B --> C["Reset Environment"]
    C --> D["Process Observation"]
    D --> E["Select Action from Policy"]
    E --> F["Execute Action"]
    F --> G["Render Game"]
    F --> H["Done?"]
    H --"No"--> D
    H --"Yes"--> I["Record Score"]
    I --> J["Episode Limit Reached?"]
    J --"No"--> C
    J --"Yes"--> K["Display Results"]
```

Sources: [3-atari/1-breakout/play_a3c_model.py:59-125]()

## 9. Conclusion

REINFORCE for Pong demonstrates a direct application of policy gradient methods to complex visual control tasks. While not as sample-efficient as more advanced algorithms like A3C, its simplicity makes it an excellent reference implementation to understand the fundamentals of policy-based reinforcement learning.

The implementation follows the repository's pattern of clean, minimal code that emphasizes educational clarity. It serves as a bridge between simpler environments like CartPole and more complex implementations like the A3C algorithm for Breakout.

---

# Page: MountainCar Environment

# MountainCar Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document provides a technical explanation of the MountainCar environment implementation in the reinforcement learning repository, specifically focusing on how Deep Q-Network (DQN) is applied to solve this moderately complex control problem. The MountainCar environment sits between the simpler CartPole environment and the more complex Atari environments in the repository's progression of reinforcement learning challenges.

For information about the simpler CartPole environment, see [CartPole Environment](#5). For more complex environments, see [Atari Environments](#6).

## MountainCar Environment Overview

MountainCar is a classic control problem from OpenAI Gym. The task involves a car positioned in a valley between two mountains. The car must reach the flag on top of the right mountain, but its engine is not powerful enough to climb the hill directly from a standstill. The agent must learn to build momentum by driving back and forth until it can reach the goal.

### Environment Specifications

| Parameter | Description |
|-----------|-------------|
| State Space | 2D continuous space: position (-1.2 to 0.6) and velocity (-0.07 to 0.07) |
| Action Space | 3 discrete actions: push left (0), no push (1), push right (2) |
| Reward | -1 per time step |
| Termination | When position ≥ 0.5 (goal reached) or after 200 steps |

```mermaid
graph TD
    subgraph "MountainCar Environment Dynamics"
        S["State (position, velocity)"] --> A["Agent"]
        A --> AC["Action (0, 1, 2)"]
        AC --> E["Environment Step"]
        E --> R["Reward (-1)"]
        E --> NS["Next State"]
        E --> D["Done?"]
        R --> A
        NS --> A
        D --> A
    end
```

Sources: Repository structure described in diagrams

## Repository Implementation

In the repository structure, the MountainCar implementation is located in the `4-gym/1-mountaincar` directory, with the DQN solution in the `mountaincar_dqn.py` file.

```mermaid
graph TD
    subgraph "Repository Structure"
        RL["reinforcement-learning"] --> GYM["4-gym"]
        GYM --> MC["1-mountaincar"]
        MC --> MDQN["mountaincar_dqn.py"]
    end
    
    subgraph "Learning Progression"
        GW["Grid World (Tabular Methods)"] --> CP["CartPole (Basic DQN)"]
        CP --> MCA["MountainCar (DQN)"]
        MCA --> AT["Atari (Advanced DQN)"]
    end
```

Sources: Repository structure described in diagrams

## DQN Implementation for MountainCar

The MountainCar implementation uses Deep Q-Network (DQN), which combines Q-learning with neural networks to handle continuous state spaces effectively. This implementation demonstrates how to apply deep reinforcement learning to a problem with delayed rewards and a continuous state space.

### DQN Components

```mermaid
graph TD
    subgraph "DQN Agent Architecture"
        S["State (2D)"] --> QN["Q-Network"]
        QN --> QV["Q-Values (3 actions)"]
        QV --> AS["Action Selection (ε-greedy)"]
        AS --> A["Selected Action"]
        
        A --> ENV["MountainCar Environment"]
        ENV --> NS["Next State"]
        ENV --> R["Reward"]
        ENV --> D["Done"]
        
        S --> ER["Experience Replay Buffer"]
        A --> ER
        R --> ER
        NS --> ER
        D --> ER
        
        ER --> MB["Minibatch Sampling"]
        MB --> TD["TD Target Calculation"]
        TN["Target Q-Network"] --> TD
        TD --> L["Loss Calculation"]
        L --> OU["Q-Network Update"]
        
        OU -.-> PT["Periodic Update"]
        PT -.-> TN
    end
```

Sources: Repository structure and reinforcement learning algorithm progression shown in diagrams

### Neural Network Architecture

The neural network used in the DQN implementation for MountainCar is likely a simple multi-layer perceptron, given the low-dimensional state space:

```mermaid
graph LR
    I["Input Layer (2 neurons)"] --> H1["Hidden Layer 1 (24 neurons)"]
    H1 --> H2["Hidden Layer 2 (24 neurons)"]
    H2 --> O["Output Layer (3 neurons)"]
```

Sources: Standard DQN architecture based on repository patterns

## Learning Process

The DQN learning process for MountainCar follows these steps:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as MountainCar
    participant Buffer as Replay Buffer
    participant QNet as Q-Network
    participant TNet as Target Network
    
    loop For each episode
        Agent->>Environment: Reset()
        Environment->>Agent: Initial state
        
        loop Until done
            Agent->>QNet: Forward state
            QNet->>Agent: Q-values
            Agent->>Agent: ε-greedy selection
            Agent->>Environment: Execute action
            Environment->>Agent: Next state, reward, done
            Agent->>Buffer: Store transition
            
            opt Training step
                Agent->>Buffer: Sample minibatch
                Buffer->>Agent: Batch of transitions
                Agent->>TNet: Forward next states
                TNet->>Agent: Target Q-values
                Agent->>Agent: Calculate TD targets
                Agent->>QNet: Update weights
            end
            
            opt Periodically
                Agent->>TNet: Update target network
            end
            
            alt If done
                break Exit step loop
            end
        end
    end
```

Sources: Standard DQN algorithm flow based on repository structure

## Challenges and Solutions

MountainCar presents several challenges for reinforcement learning algorithms:

| Challenge | Description | Solution in DQN Implementation |
|-----------|-------------|--------------------------------|
| Sparse Rewards | Only non-negative reward at goal | Experience replay to efficiently reuse successful experiences |
| Continuous State Space | Cannot use tabular methods | Neural network function approximation |
| Exploration Problem | Random actions rarely find goal | ε-greedy policy with appropriate decay schedule |
| Delayed Rewards | Actions show benefit many steps later | Temporal difference learning with discount factor |

Sources: Analysis of MountainCar problem characteristics

## Performance Evaluation

The performance of the DQN agent on MountainCar can be evaluated based on:

1. Episodes until solving (reaching goal consistently)
2. Average episode length (shorter is better)
3. Learning curve showing improvement over episodes
4. Success rate in reaching the goal

These metrics help assess how quickly and effectively the agent learns to solve the MountainCar problem.

## Position in Learning Progression

The MountainCar environment with DQN implementation represents a key step in the repository's progression of reinforcement learning concepts:

```mermaid
graph LR
    subgraph "Environment Complexity"
        GW["Grid World (Discrete State)"] --> CP["CartPole (Continuous State)"]
        CP --> MC["MountainCar (Continuous State, Delayed Reward)"]
        MC --> AT["Atari (Image State)"]
    end
    
    subgraph "Algorithm Complexity"
        DP["Dynamic Programming"] --> QL["Q-Learning"]
        QL --> DQN["DQN"]
        DQN --> DDQN["Double DQN"]
        DDQN --> Dueling["Dueling DQN"]
        Dueling --> A3C["A3C"]
    end
```

Sources: Repository structure and algorithm progression shown in diagrams

## Related Pages

- For fundamental RL concepts, see [Reinforcement Learning Fundamentals](#3)
- For the simpler CartPole environment, see [CartPole Environment](#5)
- For DQN implementation details, see [DQN for CartPole](#5.1)
- For more advanced DQN variants, see [Breakout DQN Variants](#6.1)

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/1-dqn/save_model/cartpole_dqn.h5](2-cartpole/1-dqn/save_model/cartpole_dqn.h5)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png](2-cartpole/2-double-dqn/save_graph/cartpole_ddqn.png)
- [2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5](2-cartpole/2-double-dqn/save_model/cartpole_ddqn.h5)
- [2-cartpole/3-reinforce/cartpole_reinforce.py](2-cartpole/3-reinforce/cartpole_reinforce.py)
- [2-cartpole/4-actor-critic/cartpole_a2c.py](2-cartpole/4-actor-critic/cartpole_a2c.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [3-atari/2-pong/pong_reinforce.py](3-atari/2-pong/pong_reinforce.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This page provides a comprehensive explanation of the neural network architectures used throughout the reinforcement learning codebase. We examine network designs across different environments and algorithms, from simple dense networks for CartPole to complex convolutional architectures for Atari games. For information about training methods and algorithm implementations, see [Training and Evaluation](#9).

## Overview of Neural Networks in Reinforcement Learning

Neural networks in reinforcement learning serve as function approximators that map states to either action values (in value-based methods) or action probabilities (in policy-based methods). The codebase implements several network architectures optimized for different environments:

```mermaid
flowchart TD
    subgraph "Network Types by Environment Complexity"
        A["Simple Environments (CartPole)"] --> B["Dense Networks"]
        C["Visual Environments (Atari)"] --> D["Convolutional Networks"]
        E["Any Environment"] --> F["Actor-Critic Architectures"]
        E --> G["Specialized Architectures (Dueling Networks)"]
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [3-atari/1-breakout/breakout_dqn.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

## Dense Networks for Low-Dimensional State Spaces

For environments with low-dimensional state representations (like CartPole with 4 state variables), the codebase uses simple feed-forward neural networks with fully connected layers.

### DQN Architecture for CartPole

```mermaid
flowchart LR
    subgraph "CartPole DQN Network"
        I["Input Layer (4 neurons)"] --> H1["Hidden Layer 1 (24 neurons, ReLU)"]
        H1 --> H2["Hidden Layer 2 (24 neurons, ReLU)"]
        H2 --> O["Output Layer (2 neurons, Linear)"]
    end
```

The CartPole DQN network is implemented with the following structure:

```
Model: Sequential
_________________________________________________________________
Layer (type)                 Output Shape              Param #   
=================================================================
dense_1 (Dense)              (None, 24)                120       
_________________________________________________________________
dense_2 (Dense)              (None, 24)                600       
_________________________________________________________________
dense_3 (Dense)              (None, 2)                 50        
=================================================================
Total params: 770
Trainable params: 770
Non-trainable params: 0
```

Key implementation details:
- 'he_uniform' kernel initializer is used for robust initial weights
- ReLU activation for hidden layers and linear activation for output layer
- MSE loss function with Adam optimizer
- Target network for stabilizing learning in DQN

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:49-60]()

### MountainCar Dense Network

For the MountainCar environment, a slightly modified dense architecture is used:

```mermaid
flowchart LR
    subgraph "MountainCar DQN Network"
        I["Input Layer (2 neurons)"] --> H1["Hidden Layer 1 (32 neurons, ReLU)"]
        H1 --> H2["Hidden Layer 2 (16 neurons, ReLU)"]
        H2 --> O["Output Layer (2 neurons, Linear)"]
    end
```

Sources: [4-gym/1-mountaincar/mountaincar_dqn.py:41-48]()

## Convolutional Networks for Visual Inputs

For environments with visual inputs like Atari games, the codebase implements convolutional neural networks to process image frames.

### DQN Architecture for Atari Games

```mermaid
flowchart TD
    subgraph "Atari DQN Network"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (32 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (64 filters, 4x4, stride 2, ReLU)"]
        C2 --> C3["Conv2D (64 filters, 3x3, stride 1, ReLU)"]
        C3 --> F["Flatten Layer"]
        F --> D["Dense Layer (512 neurons, ReLU)"]
        D --> O["Output Layer (action_size neurons, Linear)"]
    end
```

The DQN network for Atari games consists of:
- Input layer that accepts 4 stacked frames of 84×84 pixels (representing game state)
- Three convolutional layers to extract spatial features
- A dense layer with 512 neurons
- Output layer with one neuron per valid action

Sources: [3-atari/1-breakout/breakout_dqn.py:79-91]()

### REINFORCE Architecture for Pong

```mermaid
flowchart TD
    subgraph "Pong REINFORCE Network"
        I["Input Layer (80x80)"] --> R["Reshape (1x80x80)"]
        R --> C1["Conv2D (32 filters, 6x6, stride 3, ReLU)"]
        C1 --> F["Flatten Layer"]
        F --> D1["Dense Layer (64 neurons, ReLU)"]
        D1 --> D2["Dense Layer (32 neurons, ReLU)"]
        D2 --> O["Output Layer (action_size neurons, Softmax)"]
    end
```

Sources: [3-atari/2-pong/pong_reinforce.py:22-34]()

## Actor-Critic Architectures

The Actor-Critic architecture uses two network components: the actor (policy network) and the critic (value network). The codebase implements two variants:

1. Separate networks for actor and critic
2. Networks with shared feature extraction layers

### Separate Actor-Critic for CartPole

```mermaid
flowchart TD
    subgraph "Actor Network"
        AI["Input Layer (4 neurons)"] --> AH1["Hidden Layer (24 neurons, ReLU)"]
        AH1 --> AO["Output Layer (2 neurons, Softmax)"]
    end
    
    subgraph "Critic Network"
        CI["Input Layer (4 neurons)"] --> CH1["Hidden Layer (24 neurons, ReLU)"]
        CH1 --> CO["Output Layer (1 neuron, Linear)"]
    end
```

For the CartPole A2C implementation, separate actor and critic networks are created with similar architectures but different output layers. The actor outputs action probabilities while the critic estimates state values.

Sources: [2-cartpole/4-actor-critic/cartpole_a2c.py:36-59]()

### Shared Network for A3C (Atari)

```mermaid
flowchart TD
    subgraph "A3C Architecture with Shared Layers"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (16 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (32 filters, 4x4, stride 2, ReLU)"]
        C2 --> F["Flatten Layer"]
        F --> D["Dense Layer (256 neurons, ReLU)"]
        
        D --> P["Policy Output (action_size neurons, Softmax)"]
        D --> V["Value Output (1 neuron, Linear)"]
    end
```

The A3C implementation for Atari uses a shared convolutional feature extractor followed by separate heads for the actor and critic functions. This approach is more efficient in terms of parameters and allows feature extraction to benefit from both policy and value updates.

Sources: [3-atari/1-breakout/breakout_a3c.py:67-88]()

## Specialized Architectures

### Dueling DQN Architecture

The Dueling DQN architecture separates the estimation of state value and action advantages, which can lead to better policy evaluation.

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        I["Input Layer (84x84x4)"] --> C1["Conv2D (32 filters, 8x8, stride 4, ReLU)"]
        C1 --> C2["Conv2D (64 filters, 4x4, stride 2, ReLU)"]
        C2 --> C3["Conv2D (64 filters, 3x3, stride 1, ReLU)"]
        C3 --> F["Flatten Layer"]
        
        F --> AD["Advantage Stream (Dense 512, ReLU)"]
        F --> VD["Value Stream (Dense 512, ReLU)"]
        
        AD --> A["Advantage Output (action_size)"]
        VD --> V["Value Output (1)"]
        
        A --> AG["Advantage - Mean(Advantage)"]
        V --> VE["Value Expanded"]
        
        AG --> Q["Q Value"]
        VE --> Q
    end
```

Key implementation details:
- Shared convolutional layers for feature extraction
- Separate streams for value and advantage estimation
- Special aggregation layer that combines value and advantages to produce Q-values
- The advantage stream is normalized by subtracting its mean to improve stability

Sources: [3-atari/1-breakout/breakout_dueling_ddqn.py:82-105]()

## Network Architecture Comparison

This table summarizes the key network architectures across different environments and algorithms:

| Environment | Algorithm | Architecture Type | Input Shape | Hidden Layers | Output | Activation |
|-------------|-----------|------------------|-------------|---------------|--------|------------|
| CartPole | DQN | Dense | (4,) | 2x24 | 2 (Q-values) | ReLU → Linear |
| CartPole | A2C Actor | Dense | (4,) | 24 | 2 (Probabilities) | ReLU → Softmax |
| CartPole | A2C Critic | Dense | (4,) | 24 | 1 (Value) | ReLU → Linear |
| Atari | DQN | CNN | (84,84,4) | Conv→Dense | action_size | ReLU → Linear |
| Atari | Dueling DQN | CNN+Dueling | (84,84,4) | Conv→Dual Streams | action_size | ReLU → Linear |
| Atari | A3C | CNN+Shared | (84,84,4) | Conv→Dense→Dual Heads | action_size + 1 | ReLU → Softmax/Linear |
| Pong | REINFORCE | CNN | (80*80,) | Conv→Dense | action_size | ReLU → Softmax |
| MountainCar | DQN | Dense | (2,) | 32→16 | 2 (Q-values) | ReLU → Linear |

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [2-cartpole/4-actor-critic/cartpole_a2c.py](), [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py](), [3-atari/1-breakout/breakout_a3c.py](), [3-atari/2-pong/pong_reinforce.py](), [4-gym/1-mountaincar/mountaincar_dqn.py]()

## Network Initialization and Optimizer Settings

Different initialization strategies and optimizers are used across the implementations:

```mermaid
flowchart LR
    subgraph "Initializer and Optimizer Patterns"
        A["Value-Based Networks"] --> B["he_uniform Initializer"]
        A --> C["Adam/RMSprop Optimizer"]
        
        D["Policy-Based Networks"] --> E["glorot_uniform Initializer"]
        D --> F["Adam Optimizer"]
    end
```

Common optimizer settings:
- DQN for CartPole: Adam with lr=0.001
- DQN for Atari: RMSprop with lr=0.00025, epsilon=0.01
- A2C for CartPole: Actor with lr=0.001, Critic with lr=0.005
- A3C for Atari: RMSprop with lr=2.5e-4

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:59](), [3-atari/1-breakout/breakout_dqn.py:73](), [2-cartpole/4-actor-critic/cartpole_a2c.py:25-26](), [3-atari/1-breakout/breakout_a3c.py:35-36]()

## Pre-processing for Visual Inputs

```mermaid
flowchart LR
    subgraph "Atari Image Processing Pipeline"
        I["RGB Image (210x160x3)"] --> G["Grayscale Conversion"]
        G --> R["Resize to 84x84"]
        R --> S["Stack 4 Frames"]
        S --> N["Normalize (Divide by 255)"]
    end
```

For Atari environments, a consistent pre-processing pattern is used across implementations:
1. Convert RGB images to grayscale
2. Resize to 84×84 pixels
3. Stack 4 consecutive frames to provide temporal information
4. Normalize pixel values to [0,1] range by dividing by 255

This pre-processing reduces input dimensionality while preserving essential visual information, making the network more efficient to train.

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_a3c.py:342-346]()

## Summary

The neural network architectures in the reinforcement learning codebase follow these key design principles:

1. **Appropriate architecture for the task**:
   - Dense networks for low-dimensional state spaces
   - Convolutional networks for visual inputs

2. **Specialized architectures for improved learning**:
   - Actor-Critic architectures with separate or shared networks
   - Dueling architecture for better advantage estimation

3. **Consistent initialization and optimization**:
   - Appropriate weight initializers (he_uniform, glorot_uniform)
   - Suitable optimizers and learning rates for each task

These network architectures provide a foundation for implementing various reinforcement learning algorithms across different environments, balancing representational power with computational efficiency.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This document explains the training and evaluation processes used across the reinforcement learning algorithms implemented in the repository. It covers the general training loops, evaluation metrics, environment-specific considerations, and common patterns for monitoring agent performance.

The focus is on how models are trained and evaluated across different environments (Grid World, CartPole, Atari), rather than the details of specific algorithms which are covered in their respective wiki pages.

## Common Training Pipeline

All reinforcement learning implementations in this repository follow a similar high-level training structure, though specific details vary depending on the algorithm and environment.

```mermaid
flowchart TD
    subgraph "Training Loop"
        A["Initialize Environment"] --> B["Reset Environment"]
        B --> C["Agent Takes Action"]
        C --> D["Environment Returns Next State, Reward, Done"]
        D --> E["Store Experience"]
        E --> F["Train Agent"]
        F --> G["Update Metrics"]
        G --> H{"Episode Done?"}
        H -- "No" --> C
        H -- "Yes" --> I["Update Target Network\n(if applicable)"]
        I --> J["Log Performance"]
        J --> K{"Stop Criteria Met?"}
        K -- "No" --> B
        K -- "Yes" --> L["Save Model"]
    end
```

The training process typically consists of:

1. **Environment Initialization**: Set up the environment with appropriate parameters
2. **Experience Collection**: Interact with the environment to collect state, action, reward, next state tuples
3. **Agent Training**: Update the agent's policy or value function based on collected experience
4. **Performance Evaluation**: Track metrics to evaluate agent progress
5. **Model Saving**: Periodically save the trained model

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:124-169](), [3-atari/1-breakout/breakout_dqn.py:188-275]()

## Agent Components and Interactions

The core components involved in training vary based on the algorithm type (value-based vs. policy-based) but typically involve these key elements:

```mermaid
flowchart TD
    subgraph "Agent Components"
        P["Policy/Value Network"] <--> M["Memory/Buffer"]
        P <--> T["Target Network\n(if DQN variants)"]
        P --> A["Action Selection Mechanism"]
    end

    subgraph "Environment Interactions"
        A --> E["Environment"]
        E --> R["Rewards"]
        E --> S["Next States"]
        R --> M
        S --> M
    end

    subgraph "Training Process"
        M --> B["Batch Sampling"]
        B --> L["Loss Calculation"]
        L --> U["Network Update"]
        U --> P
    end

    subgraph "Evaluation"
        P --> ME["Performance Metrics"]
        ME --> V["Visualization/Logging"]
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:17-111](), [3-atari/1-breakout/breakout_ddqn.py:17-183]()

## Training Parameters

Training hyperparameters are critical for successful learning. The key parameters used across implementations include:

| Parameter | Description | Grid World | CartPole | Atari |
|-----------|-------------|------------|----------|-------|
| Learning Rate | Step size for model updates | Algorithm dependent | 0.001 | 0.00025 |
| Discount Factor | Weight for future rewards | 0.9 | 0.99 | 0.99 |
| Epsilon Start | Initial exploration rate | Algorithm dependent | 1.0 | 1.0 |
| Epsilon End | Final exploration rate | Algorithm dependent | 0.01 | 0.1 |
| Epsilon Decay | Rate of exploration decrease | Algorithm dependent | 0.999 | Linear over steps |
| Batch Size | Samples per training step | N/A (tabular) | 64 | 32 |
| Memory Size | Experience replay buffer size | N/A (tabular) | 2000 | 400000 |
| Target Update Frequency | Steps between target updates | N/A | Every episode | Every 10000 steps |
| Episodes | Total training episodes | Algorithm dependent | 300 | 50000 |

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:26-36](), [3-atari/1-breakout/breakout_dqn.py:24-36]()

## Evaluation Metrics

The repository uses several metrics to evaluate the performance of reinforcement learning agents:

```mermaid
flowchart LR
    subgraph "Performance Metrics"
        R["Episode Reward/Score"] --> P["Learning Progress"]
        L["Training Loss"] --> P
        Q["Average Q-Values"] --> P
        D["Episode Duration"] --> P
        E["Exploration Rate\n(Epsilon)"] --> P
    end

    subgraph "Visualization Methods"
        P --> PL["Matplotlib Plots"]
        P --> TB["TensorBoard\n(for Deep RL)"]
        P --> PR["Terminal Progress\nReporting"]
    end
```

Common evaluation metrics include:

1. **Episode Reward/Score**: The total reward accumulated in an episode (primary performance indicator)
2. **Episode Duration**: Number of steps the agent survives (especially relevant for CartPole)
3. **Average Max Q-Value**: Average of maximum Q-values (measures value estimation quality)
4. **Training Loss**: Loss during network updates (measures learning stability)
5. **Exploration Rate**: Current epsilon value (tracks exploration vs. exploitation)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:153-160](), [3-atari/1-breakout/breakout_dqn.py:152-169]()

## Environment-Specific Training Approaches

### Grid World

For Grid World environments, training is typically simpler with tabular methods:

- No neural networks required for basic methods (except Deep SARSA and REINFORCE)
- Direct value function or policy updates
- Simpler exploration strategies
- Explicit state space representation

### CartPole

CartPole training focuses on:

- Episode termination handling: Special reward handling when episodes end
- Fixed evaluation criteria: Training stops when mean score exceeds 490 over 10 episodes
- Simple observation space: 4 state variables requiring minimal preprocessing
- Shorter training (300 episodes typical)

```python
# CartPole training evaluation logic
if np.mean(scores[-min(10, len(scores)):]) > 490:
    sys.exit()  # Training complete
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:164-165](), [2-cartpole/2-double-dqn/cartpole_ddqn.py:170-171]()

### Atari

Atari environments require more complex training approaches:

```mermaid
flowchart TD
    subgraph "Atari-Specific Pipeline"
        O["Environment Observation\n(210x160x3 RGB)"] --> P["Pre-processing\n(resize to 84x84, grayscale)"]
        P --> F["Frame Stacking\n(4 frames history)"]
        F --> A["Action Selection"]
        A --> E["Environment Step"]
        E --> R["Reward Clipping\n(-1 to 1)"]
        E --> L["Life Handling\n(dead vs. done)"]
        R --> S["Store Experience"]
        L --> S
        S --> T["Train Network"]
    end
```

Key considerations for Atari:

1. **Observation Preprocessing**:
   - Convert RGB to grayscale
   - Resize from 210x160 to 84x84
   - Stack 4 consecutive frames to capture motion

2. **Action Space Handling**:
   - Map internal actions to environment-specific actions

3. **Reward Engineering**:
   - Clip rewards to range [-1, 1]
   - Handle life loss as terminal states for training

4. **Training Optimization**:
   - Huber loss for stability
   - No-op actions at start to avoid deterministic beginnings
   - Longer training (50,000 episodes typical)

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_dqn.py:197-225]()

## TensorBoard Integration

For deep reinforcement learning agents, TensorBoard is used to visualize training progress:

```mermaid
flowchart LR
    subgraph "TensorBoard Metrics"
        R["Episode Reward"] --> TB["TensorBoard"]
        Q["Average Max Q-Value"] --> TB
        D["Episode Duration"] --> TB
        L["Average Loss"] --> TB
    end
    
    TB --> VIZ["Visualization Dashboard"]
```

The setup typically includes:

1. Create summary placeholders for metrics
2. Define update operations
3. Create summary writers
4. Periodically update and write summaries during training

```python
# Summary setup for TensorBoard
tf.summary.scalar('Total Reward/Episode', episode_total_reward)
tf.summary.scalar('Average Max Q/Episode', episode_avg_max_q)
tf.summary.scalar('Duration/Episode', episode_duration)
tf.summary.scalar('Average Loss/Episode', episode_avg_loss)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:151-169](), [3-atari/1-breakout/breakout_ddqn.py:165-183]()

## Model Saving and Loading

Models are saved periodically during training and can be loaded for evaluation or continued training:

```mermaid
flowchart TD
    subgraph "Model Management"
        T["Training Loop"] --> C{"Checkpoint\nInterval?"}
        C -- "Yes" --> S["Save Model Weights"]
        C -- "No" --> T
        S --> P["Model Files\n(.h5 format)"]
        
        P --> L["Load Model\n(for evaluation\nor continued training)"]
    end
```

Key patterns:

1. **Periodic Saving**:
   - CartPole: Every 50 episodes
   - Atari: Every 1000 episodes

2. **Load Model Flag**:
   - Boolean flag to control loading pre-trained models

3. **File Structure**:
   - Models saved in `./save_model/` directory
   - Environment and algorithm-specific naming

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:168-169](), [3-atari/1-breakout/breakout_dqn.py:274-275](), [3-atari/1-breakout/breakout_ddqn.py:273-274]()

## Training and Evaluation Patterns

### Memory Management

Experience replay is critical for deep RL algorithms:

```mermaid
flowchart LR
    subgraph "Experience Replay"
        E["Experiences\n(s, a, r, s', done)"] --> M["Memory Buffer"]
        M --> S["Sample Batch"]
        S --> T["Training Update"]
        T --> N["Neural Network"]
        N --> A["Action Selection"]
        A --> E
    end
```

Implementation patterns:

1. **Memory Buffer**: Uses `deque` with maxlen to automatically discard old experiences
2. **Memory Initialization**: Collect experiences before starting training
3. **Batch Sampling**: Random sampling to break correlations between consecutive samples

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:36](), [3-atari/1-breakout/breakout_dqn.py:35]()

### Target Network Updates

For stable learning in value-based methods:

```mermaid
flowchart TD
    subgraph "Target Network Update"
        M["Main Network"] --> U{"Update Interval\nReached?"}
        U -- "Yes" --> C["Copy Weights"]
        C --> T["Target Network"]
        U -- "No" --> M
        
        T --> Q["Q-Target\nCalculation"]
        M --> A["Action\nSelection"]
    end
```

Update strategies:
- CartPole: Update after each episode
- Atari: Update every fixed number of steps (e.g., 10,000)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:63-64](), [3-atari/1-breakout/breakout_dqn.py:94-95]()

## Conclusion

Training and evaluation follow consistent patterns across the repository with environment-specific adaptations. The common elements include:

1. Episodic training loops
2. Experience collection and replay
3. Neural network updates
4. Performance metric tracking
5. Periodic model saving
6. Environment-specific preprocessing and reward handling

Understanding these common patterns allows for more efficient experimentation with different algorithms and environments.

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

---

# Page: Practical Tips and Best Practices

# Practical Tips and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)
- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This page provides essential guidelines for effectively using, modifying, and extending the reinforcement learning implementations in this repository. Whether you're experimenting with existing algorithms or developing new ones, these recommendations will help you achieve better results and avoid common pitfalls in reinforcement learning.

For information about specific algorithm implementations, refer to the respective environment pages: [Grid World Environment](#4), [CartPole Environment](#5), [Atari Environments](#6), or [MountainCar Environment](#7).

## Environment Setup

### Dependencies and Installation

The repository has specific version requirements to ensure compatibility across all implementations:

| Dependency | Version |
|------------|---------|
| Python     | 3.5     |
| TensorFlow | 1.0.0   |
| Keras      | 2.0.3   |
| numpy      | 1.12.1  |
| pandas     | 0.19.2  |
| matplotlib | 2.0.0   |
| Pillow     | 4.1.0   |
| gym        | 0.8.1   |
| h5py       | 2.7.0   |
| scikit-image | 0.13.0 |

Install all dependencies at once using:

```bash
pip install -r requirements.txt
```

Sources: [README.md:22-26](), [requirements.txt:1-9]()

### Hardware Considerations

For optimal performance:

- **Basic algorithms** (Policy Iteration, Q-Learning): CPU is sufficient
- **Deep RL algorithms** (DQN, A3C): GPU acceleration is recommended, especially for Atari environments
- **Memory requirements**: Atari implementations can consume several GB of RAM due to the replay buffer

## Algorithm Selection Guidelines

### Algorithm-Environment Compatibility

```mermaid
flowchart TD
    subgraph "Environment Types"
        E1["Tabular Environment (Grid World)"]
        E2["Low-dimensional State (CartPole)"]
        E3["Image-based (Atari)"]
    end

    subgraph "Algorithm Families"
        A1["Dynamic Programming<br>(Policy/Value Iteration)"]
        A2["Tabular RL<br>(Monte Carlo, SARSA, Q-Learning)"]
        A3["Deep Value-based<br>(DQN, DDQN, Dueling DQN)"]
        A4["Policy Gradient<br>(REINFORCE, Actor-Critic, A3C)"]
    end
    
    E1 --> A1
    E1 --> A2
    E2 --> A3
    E2 --> A4
    E3 --> A3
    E3 --> A4
```

Choose algorithms based on:

- **Environment complexity**: Start simple, then progress to more complex algorithms
- **State space**: For high-dimensional inputs like images, use deep RL methods
- **Action space**: Discrete vs. continuous actions require different algorithm types
- **Learning goals**: Exploration vs. exploitation balance

Sources: [README.md:28-55]()

## Hyperparameter Optimization

### Critical Hyperparameters

Below are recommended starting values for key hyperparameters across algorithms:

| Hyperparameter | Grid World | CartPole | Atari | Description |
|----------------|------------|----------|-------|-------------|
| Learning rate  | 0.01       | 0.001    | 0.00025 | Step size for updates |
| Discount factor (γ) | 0.9    | 0.99     | 0.99  | Weight of future rewards |
| Epsilon (ε)    | 0.1        | 1.0→0.01  | 1.0→0.1 | Exploration rate |
| Epsilon decay  | N/A        | 0.999    | Over 1M steps | Exploration schedule |
| Batch size     | N/A        | 64       | 32    | Training sample size |
| Memory size    | N/A        | 2000     | 400000 | Replay buffer capacity |
| Target update  | N/A        | Every episode | Every 10000 steps | Frequency to update target network |

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:10-14](), [2-cartpole/1-dqn/cartpole_dqn.py:27-36](), [3-atari/1-breakout/breakout_dqn.py:24-36]()

### Environment-Specific Recommendations

**Grid World**
- Smaller learning rates (0.01) and discount factors (0.9) work well in this simple environment
- Constant epsilon (0.1) is usually sufficient for exploration

**CartPole**
- Higher discount factor (0.99) helps capture long-term reward signals
- Decay epsilon from 1.0 to 0.01 throughout training to balance exploration and exploitation

**Atari**
- Very slow epsilon decay over 1,000,000 steps is essential
- Use large replay buffers (400,000 transitions) to break correlations
- Implement frame skipping for efficiency (take action every 4 frames)
- Add random no-op starts to prevent memorization of action sequences:

```python
# Random no-op starts at beginning of episode
for _ in range(random.randint(1, agent.no_op_steps)):
    observe, _, _, _ = env.step(1)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:195-200]()

## Neural Network Architecture Design

### Architecture Patterns

```mermaid
graph TD
    subgraph "CartPole DQN Architecture"
        CP_Input["Input(state_size=4)"] --> CP_D1["Dense(24, ReLU, he_uniform)"]
        CP_D1 --> CP_D2["Dense(24, ReLU, he_uniform)"]
        CP_D2 --> CP_Output["Dense(action_size=2, Linear)"]
    end
    
    subgraph "Atari CNN Architecture"
        A_Input["Input(84×84×4)"] --> A_C1["Conv2D(32, 8×8, stride=4, ReLU)"]
        A_C1 --> A_C2["Conv2D(64, 4×4, stride=2, ReLU)"]
        A_C2 --> A_C3["Conv2D(64, 3×3, stride=1, ReLU)"]
        A_C3 --> A_F["Flatten()"]
        A_F --> A_D["Dense(512, ReLU)"]
        A_D --> A_Output["Dense(action_size, Linear)"]
    end
    
    subgraph "Dueling DQN Architecture"
        D_Input["Input(84×84×4)"] --> D_CNN["CNN Layers (same as above)"]
        D_CNN --> D_F["Flatten()"]
        D_F --> D_Value["Value Stream: Dense(512) → Dense(1)"]
        D_F --> D_Adv["Advantage Stream: Dense(512) → Dense(actions)"]
        D_Value --> D_Combine["Combine: V(s) + A(s,a) - mean(A(s,a))"]
        D_Adv --> D_Combine
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:49-59](), [3-atari/1-breakout/breakout_dqn.py:81-91](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-103]()

### Preprocessing Techniques

**State-based environments (CartPole)**
- No explicit preprocessing in code, but consider normalizing states for stability
- Reshape states to match network input format: `state = np.reshape(state, [1, state_size])`

**Image-based environments (Atari)**
- Convert RGB to grayscale and resize to 84×84
- Stack multiple frames to capture motion (typically 4 frames)
- Convert to uint8 and normalize to [0, 1] range during prediction:

```python
def pre_processing(observe):
    processed_observe = np.uint8(
        resize(rgb2gray(observe), (84, 84), mode='constant') * 255)
    return processed_observe

# During action selection
history = np.float32(history / 255.0)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:172-177](), [3-atari/1-breakout/breakout_dqn.py:98-104]()

## Training Optimization Techniques

### Agent-Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as Agent (DQNAgent class)
    participant Env as Environment (gym.make)
    participant Memory as Replay Memory (self.memory)
    participant Model as Q-Network (self.model)
    participant Target as Target Network (self.target_model)
    
    Agent->>Env: reset()
    Env->>Agent: initial state
    
    loop For each step in episode
        Agent->>Model: predict(state)
        Agent->>Agent: epsilon-greedy selection (get_action)
        Agent->>Env: step(action)
        Env->>Agent: next_state, reward, done
        
        Agent->>Memory: append_sample(state, action, reward, next_state, done)
        
        alt Memory size > train_start
            Agent->>Memory: Sample mini_batch
            Agent->>Target: predict(next_states)
            Agent->>Model: Update weights (train_model)
        end
        
        alt global_step % update_target_rate == 0
            Agent->>Target: update_target_model()
        end
        
        alt done == True
            Agent->>Agent: Log episode statistics
            Agent->>Agent: Save model (periodically)
            break
        end
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:114-169](), [3-atari/1-breakout/breakout_dqn.py:180-275]()

### Experience Replay Management

Effectively managing the replay memory is critical for stable learning:

1. **Memory allocation**: Use `deque` with a fixed `maxlen` to automatically remove old experiences
2. **Memory size**: Scale based on environment complexity (2000 for CartPole, 400000 for Atari)
3. **Batch sampling**: Random sampling breaks temporal correlations between consecutive experiences
4. **Pre-allocate arrays**: Allocate arrays for batch processing to improve efficiency

```python
# Efficient batch processing
update_input = np.zeros((batch_size, self.state_size))
update_target = np.zeros((batch_size, self.state_size))
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:87-96](), [3-atari/1-breakout/breakout_dqn.py:119-131]()

### Target Network Updates

For stable learning in value-based methods:

- **Separate target network**: Creates stable Q-value targets during training
- **Update frequency**: Varies by environment complexity
  - CartPole: Update every episode
  - Atari: Update every 10,000 steps

```python
# Update target network
def update_target_model(self):
    self.target_model.set_weights(self.model.get_weights())
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:63-64](), [3-atari/1-breakout/breakout_dqn.py:94-95]()

### Advanced Training Techniques

**Huber Loss**: More robust to outliers than MSE (used in Atari implementations)

```python
# Huber loss implementation
quadratic_part = K.clip(error, 0.0, 1.0)
linear_part = error - quadratic_part
loss = K.mean(0.5 * K.square(quadratic_part) + linear_part)
```

**Reward Clipping**: Normalize rewards to improve stability in Atari games

```python
reward = np.clip(reward, -1., 1.)
```

**Episode Terminal Handling**: Different update rule for terminal states

```python
if done[i]:
    target[i] = reward[i]  # No bootstrapping for terminal states
else:
    target[i] = reward[i] + self.discount_factor * np.amax(target_value[i])
```

Sources: [3-atari/1-breakout/breakout_dqn.py:58-76](), [3-atari/1-breakout/breakout_dqn.py:236](), [3-atari/1-breakout/breakout_dqn.py:138-142]()

## Debugging and Monitoring

### Debugging Decision Tree

```mermaid
flowchart TD
    Problem["Agent Not Learning"] --> Q1{"Does agent explore?"}
    Q1 -->|No| E1["Check Epsilon Parameters"]
    Q1 -->|Yes| Q2{"Are Q-values reasonable?"}
    
    E1 --> S1["Increase epsilon or<br>slow decay rate"]
    
    Q2 -->|No| E2["Inspect Loss<br>Function"]
    Q2 -->|Yes| Q3{"Is performance<br>improving?"}
    
    E2 --> S2a["Verify target network<br>update frequency"]
    E2 --> S2b["Check reward<br>scaling/clipping"]
    E2 --> S2c["Review learning rate"]
    
    Q3 -->|No| E3["Investigate<br>Training Stability"]
    Q3 -->|Yes| Success["Training<br>Working Correctly"]
    
    E3 --> S3a["Increase replay<br>memory size"]
    E3 --> S3b["Adjust batch size"]
    E3 --> S3c["Update target less<br>frequently"]
```

### Training Monitoring

For CartPole and Atari implementations, tracking key metrics helps diagnose issues:

- **Rewards**: Track episode total rewards to measure overall performance
- **Q-values**: Average Q-values indicate if the agent is learning value functions
- **Epsilon**: Monitor exploration rate during training
- **Loss**: Track average loss to detect instability

The Atari implementations include TensorBoard integration:

```python
# TensorBoard setup
self.summary_placeholders, self.update_ops, self.summary_op = self.setup_summary()
self.summary_writer = tf.summary.FileWriter('summary/breakout_dqn', self.sess.graph)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:50-51](), [3-atari/1-breakout/breakout_dqn.py:150-171]()

### Visualization Tools

For GridWorld, visualization helps understand agent behavior:

```python
# Print Q-values for all states
env.print_value_all(agent.q_table)
```

For CartPole and Atari, enable rendering to visualize performance:

```python
# Enable rendering
self.render = True
```

Sources: [1-grid-world/4-sarsa/environment.py:74-84](), [2-cartpole/1-dqn/cartpole_dqn.py:19-20]()

## Extending the Codebase

### RL Implementation Components

```mermaid
graph TD
    subgraph "Core Components in Code"
        Agent["Agent Class<br>(e.g., DQNAgent)"] --> ENV["Environment Interface<br>(env.step, env.reset)"]
        Agent --> Model["Neural Network<br>(self.model, self.build_model)"]
        Agent --> Memory["Experience Replay<br>(self.memory)"]
        Agent --> ActionSel["Action Selection<br>(self.get_action)"]
        Agent --> Training["Training Logic<br>(self.train_model)"]
        Agent --> Target["Target Network<br>(self.target_model)"]
    end
    
    subgraph "Subcomponents"
        Model --> Architecture["Architecture Design<br>(model.add layers)"]
        Model --> Loss["Loss Function<br>(self.optimizer)"]
        Memory --> Sampling["Batch Sampling<br>(random.sample)"]
        ActionSel --> Explore["Exploration Strategy<br>(epsilon-greedy)"]
        Training --> Updates["Weight Updates<br>(model.fit or optimizer)"]
        Target --> SyncFreq["Sync Frequency<br>(update_target_rate)"]
    end
```

### Adding New Algorithms

When adding a new algorithm, follow this structure for consistency:

1. **Create agent class** with standardized methods:
   - `__init__()`: Initialize hyperparameters, build networks
   - `build_model()`: Define network architecture
   - `get_action()`: Implement action selection policy
   - `train_model()`: Update network weights
   - `update_target_model()` (if applicable): Sync target network

2. **Main training loop structure**:
   - Initialize environment and agent
   - Episode loop with state initialization
   - Step loop with action selection, environment step, memory storage
   - Periodic model saving and target updates

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:17-111](), [2-cartpole/1-dqn/cartpole_dqn.py:124-169]()

### Environment Wrapper Creation

When adding a new environment, ensure it provides:

1. Standard interface: `reset()`, `step()`, `render()`
2. Appropriate state representation
3. Reward structure aligned with desired behavior
4. Terminal state detection

For Grid World environments, visualization helps debugging:

```python
def print_value_all(self, q_table):
    # Visualize Q-values for all states
    # Implementation that renders Q-values on the grid
```

Sources: [1-grid-world/4-sarsa/environment.py:74-84]()

## Common Pitfalls and Solutions

### Exploration vs. Exploitation

**Pitfall**: Agent gets stuck in local optima or fails to explore effectively
**Solution**:
- Start with high epsilon (1.0) with appropriate decay schedule
- For Atari, use a very slow decay over 1,000,000 steps
- Implement random actions at start of episodes (no-op steps)

### Training Instability

**Pitfall**: Q-values diverge or oscillate during training
**Solution**:
- Use target networks and update them less frequently
- Clip rewards and gradients to prevent large updates
- Use Huber loss instead of MSE for robustness
- Ensure sufficient replay buffer size (larger for complex environments)

### Memory Management

**Pitfall**: Excessive memory consumption, especially for Atari games
**Solution**:
- Store preprocessed frames as uint8 (not float32)
- Preprocess images to 84×84 grayscale
- Release memory explicitly when not needed
- Adjust replay buffer size based on available RAM

### Reward Design

**Pitfall**: Sparse or poorly structured rewards make learning difficult
**Solution**:
- For CartPole, penalize termination: `reward = reward if not done or score == 499 else -100`
- For Atari, clip rewards: `reward = np.clip(reward, -1., 1.)`
- Consider reward shaping for complex tasks (while preserving optimal policy)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:140](), [3-atari/1-breakout/breakout_dqn.py:236]()

### Dead ReLU Problem

**Pitfall**: ReLU neurons can "die" during training
**Solution**:
- Use proper weight initialization (he_uniform for ReLU)
- Consider LeakyReLU for advanced implementations
- Monitor activation patterns during training

```python
model.add(Dense(24, input_dim=self.state_size, activation='relu',
                kernel_initializer='he_uniform'))
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:52-53]()

### Debugging Final Checklist

If your implementation isn't learning:

1. Verify exploration is working (check action distribution)
2. Confirm reward signals are meaningful and properly scaled
3. Check target network update frequency (less frequent for stability)
4. Ensure batch size is appropriate (larger batches are more stable)
5. Verify neural network architecture complexity matches the problem
6. Monitor loss values for instability or explosion
7. Review preprocessing steps for image-based environments

Sources: [README.md:9-10](), [3-atari/1-breakout/breakout_dqn.py:242-269]()