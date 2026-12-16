# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [docs/README.md](docs/README.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/chapter14/chapter14.md](docs/chapter14/chapter14.md)
- [docs/index.html](docs/index.html)
- [docs/res/qrcode_dangdang.png](docs/res/qrcode_dangdang.png)
- [docs/res/qrcode_jingdong.jpg](docs/res/qrcode_jingdong.jpg)
- [docs/res/qrcode_jingdong.png](docs/res/qrcode_jingdong.png)

</details>



This document provides an introduction to the Easy-RL repository (蘑菇书EasyRL), a comprehensive educational resource for reinforcement learning. This repository contains educational materials, algorithm implementations, and practical projects designed to help learners understand and apply reinforcement learning concepts.

## Purpose and Scope

Easy-RL serves as a structured educational resource for reinforcement learning, combining theoretical knowledge with practical implementations. The repository is also known as the "Mushroom Book" (蘑菇书), symbolizing how it aims to inject vitality into readers' learning journey, allowing them to explore reinforcement learning with enthusiasm and grow stronger in the field of artificial intelligence.

The material draws from multiple authoritative sources:
- Chapters 4-11 are based on Li Hongyi's "Deep Reinforcement Learning" course
- Chapters 1-2 are based on Zhou Bolei's "Reinforcement Learning Outline"
- Chapters 3 and 12 are based on Li Kejiao's "World Champion Teaches Reinforcement Learning from Scratch"

For more detailed information about specific reinforcement learning algorithms, see the corresponding pages in this wiki: [Reinforcement Learning Fundamentals](#2) and [Reinforcement Learning Algorithms](#3).

Sources: [docs/README.md:7-15]()

## Repository Structure

Easy-RL is organized into three main components:

```mermaid
graph TD
    subgraph "EasyRL Repository Structure"
        EasyRL["EasyRL Repository"] --> Documentation["Documentation System"]
        EasyRL --> Algorithms["Algorithm Implementations"]
        EasyRL --> Projects["Projects & Examples"]
        
        Documentation --> Chapters["Chapter Content"]
        Documentation --> Website["Online Documentation"]
        Documentation --> PDF["PDF Downloads"]
        Documentation --> Errata["Corrections & Updates"]
        
        Algorithms --> QLearning["Q-Learning"]
        Algorithms --> DQN["Deep Q-Networks"]
        Algorithms --> PolicyGradient["Policy Gradient"]
        Algorithms --> ActorCritic["Actor-Critic Methods"]
        
        Projects --> CliffWalking["Project 1: CliffWalking (Q-learning)"]
        Projects --> CartPole["Project 2: CartPole (DQN)"]
        Projects --> Pendulum["Project 3: Pendulum (Policy-Based)"]
    end
```

Sources: [docs/README.md:62-78]()

### Documentation System

The documentation includes 13 chapters covering various reinforcement learning topics, from basic concepts to advanced algorithms. The content is available in multiple formats:

1. **Online Documentation**: Available at https://datawhalechina.github.io/easy-rl/
2. **PDF Downloads**: Available through GitHub releases and Baidu Cloud
3. **Print Version**: Available through JD.com and Dangdang.com
4. **Errata and Updates**: Corrections to the content are maintained online

Sources: [docs/README.md:42-52](), [docs/README.md:17-41]()

### Algorithm Implementations

The repository includes implementations of various reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Algorithm Implementations"
        RL["Reinforcement Learning Algorithms"] --> Tabular["Tabular Methods"]
        RL --> DQN["Deep Q-Networks"]
        RL --> PolicyBased["Policy-Based Methods"]
        RL --> ActorCritic["Actor-Critic Methods"]
        
        Tabular --> QLearning["Q-Learning"]
        Tabular --> SARSA["SARSA"]
        Tabular --> MC["Monte Carlo"]
        
        DQN --> DoubleDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling DQN"]
        DQN --> PrioritizedDQN["Prioritized Experience Replay DQN"]
        DQN --> NoisyDQN["Noisy DQN"]
        
        PolicyBased --> VanillaPG["Vanilla Policy Gradient"]
        PolicyBased --> PPO["Proximal Policy Optimization"]
        
        ActorCritic --> A2C["Advantage Actor-Critic"]
        ActorCritic --> DDPG["Deep Deterministic Policy Gradient"]
    end
```

These implementations are available in Jupyter notebooks in the repository, providing practical examples of the theoretical concepts discussed in the chapters.

Sources: [docs/README.md:80-86](), [docs/README.md:66-78]()

### Projects and Examples

The repository includes three main practical projects:

1. **Project 1**: Implementation of Q-learning algorithm for solving the Cliff-Walking problem
2. **Project 2**: Implementation of DQN algorithm for the CartPole-v0 environment
3. **Project 3**: Implementation of Policy-Based methods for the Pendulum-v0 environment

Additionally, there are two categories of code implementations:
- **Book Code**: Code samples accompanying the chapters in the mushroom book
- **JoyRL**: A separate reinforcement learning framework with both offline and online versions

Sources: [docs/README.md:80-86](), [docs/README.md:67-77]()

## Content Organization

The educational content is organized into 13 chapters, covering a broad range of reinforcement learning topics:

| Chapter | Topic | Description |
|---------|-------|-------------|
| 1 | Reinforcement Learning Basics | Introduction to fundamental RL concepts |
| 2 | Markov Decision Processes | Mathematical framework underlying RL |
| 3 | Tabular Methods | Basic RL algorithms using tabular representations |
| 4 | Policy Gradient | Methods that directly optimize policy performance |
| 5 | Proximal Policy Optimization | The PPO algorithm |
| 6 | Deep Q-Network (Basic) | Fundamental concepts of DQN |
| 7 | Deep Q-Network (Advanced) | Advanced techniques for DQN |
| 8 | Continuous Action Spaces | Handling continuous actions in RL |
| 9 | Actor-Critic Methods | Combining policy-based and value-based approaches |
| 10 | Sparse Rewards | Dealing with sparse reward signals |
| 11 | Imitation Learning | Learning from demonstrations |
| 12 | Deep Deterministic Policy Gradient | The DDPG algorithm |
| 13 | AlphaStar Paper Review | Analysis of the AlphaStar system |

Each chapter is accompanied by exercises, and some chapters include practical projects that implement the concepts discussed.

Sources: [docs/README.md:62-78](), [docs/_sidebar.md:1-30]()

## Accessing the Materials

### Online Resources

1. **Online Documentation**: https://datawhalechina.github.io/easy-rl/
2. **GitHub Repository**: https://github.com/datawhalechina/easy-rl
3. **PDF Downloads**: Available through GitHub releases and Baidu Cloud
4. **Source Code**: Available in the GitHub repository

### Print Version

The book is published by Posts & Telecom Press and is available for purchase through JD.com and Dangdang.com.

Sources: [docs/README.md:17-52]()

## Additional Resources

### Paper Interpretations

The repository includes interpretations of classic reinforcement learning papers, which can be accessed in the `papers` folder of the repository.

### Visual Reinforcement Learning

For those interested in Visual Reinforcement Learning (VRL), which is learning control policies directly from images, there is a curated list of relevant papers available: [Awesome Visual RL](https://github.com/qiwang067/awesome-visual-rl).

### Related Resources

- **Minecraft Reinforcement Learning**: For those interested in reinforcement learning in Minecraft, see [LS-Imagine](https://github.com/qiwang067/LS-Imagine)
- **Deep Learning**: For those interested in deep learning, see [LeeDL-Tutorial](https://github.com/datawhalechina/leedl-tutorial)

Sources: [docs/README.md:89-96](), [docs/chapter14/chapter14.md:1]()

## License and Citation

The repository is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0).

When citing the material, please use:

```
Wang, Q., Yang, Y., & Jiang, J. (2022). Easy RL: Reinforcement Learning Tutorial. Posts & Telecom Press. https://github.com/datawhalechina/easy-rl
```

Sources: [docs/README.md:128-159](), [LICENSE:1-436]()

## Community and Support

The Easy-RL project is maintained by Datawhale, an open-source organization focused on AI education. The primary contributors to the project are:

- Qi Wang (Education design, chapters 1-12)
- Yiyuan Yang (Exercise design and chapter 13)
- John Jim (Algorithm implementation)

For support or to join the community discussion, you can scan the QR code in the repository to join the "Easy-RL Reader Exchange Group" WeChat channel.

Sources: [docs/README.md:104-126](), [docs/README.md:169-171]()

---

# Page: Reinforcement Learning Fundamentals

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)

</details>



This wiki page covers the core fundamentals of reinforcement learning (RL), including the basic concepts, mathematical frameworks, and key principles that underpin more advanced algorithms. For specific algorithm implementations, see [Reinforcement Learning Algorithms](#3) or the individual algorithm pages for [Tabular Methods](#3.1), [Deep Q-Networks](#3.2), [Policy Gradient Methods](#3.3), and [Actor-Critic Methods](#3.4).

## What is Reinforcement Learning?

Reinforcement learning is a type of machine learning where an agent learns to make decisions by interacting with an environment. The agent takes actions in an environment, receives rewards or penalties based on those actions, and adjusts its behavior to maximize cumulative rewards over time.

```mermaid
graph LR
    A["Agent"] --> |"Action (a)"| B["Environment"]
    B --> |"State (s)"| A
    B --> |"Reward (r)"| A
```

**Key distinctions from other machine learning paradigms:**

- Unlike supervised learning, RL doesn't require labeled training data
- RL deals with sequential decision-making rather than one-time predictions
- Feedback is often delayed (not immediate after each action)
- The agent must balance exploration (trying new actions) with exploitation (taking known good actions)

Sources: [docs/chapter1/chapter1.md:3-42](docs/chapter1/chapter1.md)

## Core Components of the RL Framework

```mermaid
graph TD
    subgraph "RL Framework"
        Agent["Agent (π)"] 
        Environment["Environment"]
        Reward["Reward Function (R)"]
        
        Agent -->|"Action (at)"| Environment
        Environment -->|"State (st+1)"| Agent
        Environment -->|"Reward (rt+1)"| Agent
        Reward -.->|"Defines"| Environment
    end
```

### Agent

The agent is the decision-maker or learner. It:
- Observes the current state of the environment
- Chooses and executes actions based on its policy
- Receives rewards and new state information
- Updates its policy or value estimates to improve future performance

### Environment

The environment:
- Receives actions from the agent
- Transitions to new states based on the current state and action
- Provides rewards and observations to the agent

### State and Observation

- **State (s)**: Complete description of the world with no hidden information
- **Observation (o)**: Partial description of the state, may omit information
- **History**: The sequence of observations, actions, and rewards up to time t: `H_t = {o₁, a₁, r₁, ..., o_t, a_t, r_t}`

### Rewards and Return

- **Reward (r)**: Scalar feedback signal indicating the immediate value of the agent's action
- **Return (G)**: Total accumulated reward, often discounted: `G_t = r_{t+1} + γr_{t+2} + γ²r_{t+3} + ...`
- **Discount factor (γ)**: Value between 0 and 1 that reduces the importance of future rewards

### Policy

- The agent's behavior strategy
- Maps states to actions (or probability distributions over actions)
- Can be deterministic: `a = π(s)`
- Or stochastic: `π(a|s) = P(a_t = a | s_t = s)`

Sources: [docs/chapter1/chapter1.md:139-172](docs/chapter1/chapter1.md), [docs/chapter1/chapter1.md:221-248](docs/chapter1/chapter1.md)

## Value Functions

Value functions estimate how good it is for an agent to be in a particular state or to take a specific action in a given state.

```mermaid
graph TD
    subgraph "Value Functions"
        StateValue["State-Value Function V(s)"]
        ActionValue["Action-Value Function Q(s,a)"]
        
        StateValue -->|"Estimates expected\nreturn from state s"| Return
        ActionValue -->|"Estimates expected\nreturn from taking\naction a in state s"| Return
        
        Return["Expected Return G_t"]
    end
```

### State-Value Function

The state-value function `V_π(s)` represents the expected return when starting in state `s` and following policy `π`:

```
V_π(s) = E_π[G_t | s_t = s]
```

### Action-Value Function (Q-Function)

The action-value function `Q_π(s,a)` represents the expected return when taking action `a` in state `s` and then following policy `π`:

```
Q_π(s,a) = E_π[G_t | s_t = s, a_t = a]
```

### Relationship Between Value Functions

The relationship between state-value and action-value functions:

```
V_π(s) = Σ_a π(a|s)Q_π(s,a)
```

Value functions enable the agent to evaluate which states are more valuable to reach and which actions are better to take in different situations.

Sources: [docs/chapter1/chapter1.md:249-260](docs/chapter1/chapter1.md), [docs/chapter2/chapter2.md:69-84](docs/chapter2/chapter2.md)

## The Markov Property and Decision Processes

The Markov property states that the future depends only on the present, not on the past. Mathematically:

```
P(s_{t+1} | s_t, a_t, s_{t-1}, a_{t-1}...) = P(s_{t+1} | s_t, a_t)
```

This property is fundamental to reinforcement learning as it allows us to make decisions based solely on the current state.

```mermaid
flowchart LR
    MP["Markov Process (MP)"]-->MRP["Markov Reward Process (MRP)"]
    MRP-->MDP["Markov Decision Process (MDP)"]
    
    MP-->|"Adds transition\nprobabilities"| States
    MRP-->|"Adds reward\nfunction"| MP
    MDP-->|"Adds actions &\ndecision making"| MRP
    
    States["States (S)"]
```

### Markov Process (MP)

A Markov Process (or Markov Chain) consists of:
- A set of states S
- A transition probability matrix P

### Markov Reward Process (MRP)

A Markov Reward Process adds a reward function to the Markov Process:
- States S
- Transition probability matrix P
- Reward function R(s)
- Discount factor γ

### Markov Decision Process (MDP)

A Markov Decision Process adds actions and decision making to the MRP:
- States S
- Actions A
- Transition probability matrix P(s'|s,a)
- Reward function R(s,a)
- Discount factor γ

MDPs provide the mathematical framework for most reinforcement learning problems.

Sources: [docs/chapter2/chapter2.md:11-45](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:62-107](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:293-321](docs/chapter2/chapter2.md)

## Bellman Equations

Bellman equations are fundamental recursive relationships that define value functions in terms of expected immediate rewards and the value of future states.

### Bellman Expectation Equation for State-Value Function

```
V_π(s) = E_π[r_{t+1} + γV_π(s_{t+1}) | s_t = s]
```

Or in expanded form:

```
V_π(s) = Σ_a π(a|s)[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Bellman Expectation Equation for Action-Value Function

```
Q_π(s,a) = E_π[r_{t+1} + γQ_π(s_{t+1},a_{t+1}) | s_t = s, a_t = a]
```

Or in expanded form:

```
Q_π(s,a) = R(s,a) + γΣ_{s'} P(s'|s,a)Σ_{a'} π(a'|s')Q_π(s',a')
```

### Bellman Optimality Equations

The Bellman optimality equations describe the value functions of the optimal policy:

```
V*(s) = max_a[R(s,a) + γΣ_{s'} P(s'|s,a)V*(s')]
```

```
Q*(s,a) = R(s,a) + γΣ_{s'} P(s'|s,a)max_{a'} Q*(s',a')
```

Bellman equations are crucial for deriving reinforcement learning algorithms like value iteration, policy iteration, Q-learning, and others.

Sources: [docs/chapter2/chapter2.md:110-196](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:360-399](docs/chapter2/chapter2.md)

## Types of Reinforcement Learning Agents

Reinforcement learning agents can be categorized based on what they learn and how they make decisions:

```mermaid
graph TD
    RL_Agents["RL Agent Types"]
    
    RL_Agents --> ValueBased["Value-Based Agents"]
    RL_Agents --> PolicyBased["Policy-Based Agents"]
    RL_Agents --> ActorCritic["Actor-Critic Agents"]
    
    RL_Agents --> ModelBased["Model-Based Agents"]
    RL_Agents --> ModelFree["Model-Free Agents"]
    
    ValueBased -->|"Learn action-value\nfunction Q(s,a)"| QTable["Q-Table/Q-Network"]
    PolicyBased -->|"Learn policy\nπ(a|s) directly"| PolicyNetwork["Policy Network"]
    ActorCritic -->|"Learn both policy\nand value function"| AC["Actor (Policy) +\nCritic (Value)"]
    
    ModelBased -->|"Learn environment\ndynamics"| Model["Transition Model\nP(s'|s,a)"]
    ModelFree -->|"Learn from\nexperience only"| NoModel["No Explicit Model"]
```

### Value-Based vs Policy-Based vs Actor-Critic

- **Value-Based Agents**: Learn a value function and derive a policy from it
  - Example: Q-learning, DQN
  - Implicit policy: `π(s) = argmax_a Q(s,a)`

- **Policy-Based Agents**: Learn the policy directly without a value function
  - Example: REINFORCE, Policy Gradient methods
  - Learn parameters θ to maximize expected return under policy πθ

- **Actor-Critic Agents**: Combine both approaches
  - Actor: Policy network that selects actions
  - Critic: Value function that evaluates actions
  - Example: A2C, PPO, DDPG

### Model-Based vs Model-Free

- **Model-Based Agents**: Learn or use a model of the environment
  - Advantages: Data-efficient, can plan ahead
  - Disadvantages: Model errors can propagate, complex to implement

- **Model-Free Agents**: Learn directly from experience without modeling the environment
  - Advantages: Simpler, more general, no model bias
  - Disadvantages: Less sample-efficient, cannot plan

Sources: [docs/chapter1/chapter1.md:311-362](docs/chapter1/chapter1.md)

## Reinforcement Learning Approaches

There are several fundamental approaches to solving reinforcement learning problems:

### Policy Evaluation (Prediction)

Calculates the value function for a given policy π.

```
V_π(s) ← Σ_a π(a|s)[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Policy Improvement

Improves the policy based on the value function.

```
π'(s) = argmax_a[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Policy Iteration

1. Policy evaluation: Compute V_π for current policy π
2. Policy improvement: Generate improved policy π'
3. Repeat until convergence

### Value Iteration

Directly computes the optimal value function without explicitly maintaining a policy.

```
V(s) ← max_a[R(s,a) + γΣ_{s'} P(s'|s,a)V(s')]
```

Sources: [docs/chapter2/chapter2.md:522-549](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:558-618](docs/chapter2/chapter2.md)

## Learning Methods

### Dynamic Programming

Dynamic programming (DP) methods solve RL problems by breaking them down into subproblems and using the Bellman equations for systematic computation of value functions.

Requirements:
- Complete knowledge of the environment (model-based)
- Finite state and action spaces
- Computation cost increases with state space size

### Monte Carlo Methods

Monte Carlo (MC) methods learn from complete episodes of experience:
- No prior knowledge of environment dynamics required (model-free)
- Only works for episodic tasks with terminating sequences
- Updates are made after complete episodes
- Simple conceptually: average returns for state-action pairs

### Temporal Difference Learning

Temporal Difference (TD) methods combine ideas from DP and MC:
- Model-free: learns from experience
- Bootstraps: updates estimates based on other estimates
- Works for continuing (non-terminating) tasks
- Updates are made at each step (online learning)
- More sample-efficient than Monte Carlo methods

```mermaid
graph LR
    DP["Dynamic Programming"] -->|"Needs model,\nBootstraps"| Bootstrap["Bootstrapping"]
    MC["Monte Carlo"] -->|"Model-free,\nSampling"| Sampling["Sampling"]
    TD["Temporal Difference"] -->|"Model-free,\nBootstraps"| Both["Sampling &\nBootstrapping"]
    
    Bootstrap --- Both
    Sampling --- Both
```

### TD(λ) and n-step Methods

TD methods can be generalized:
- TD(0): Updates based on the next state only
- TD(1): Equivalent to Monte Carlo
- TD(λ): Weighted average of n-step returns
- n-step TD: Uses returns from n steps into the future

Sources: [docs/chapter3/chapter3.md:250-362](docs/chapter3/chapter3.md)

## Exploration vs Exploitation

One of the fundamental challenges in reinforcement learning is the exploration-exploitation dilemma.

- **Exploitation**: Using the current best-known strategy to maximize reward
- **Exploration**: Trying new actions to potentially discover better strategies

```mermaid
graph TD
    Dilemma["Exploration-Exploitation\nDilemma"]
    
    Dilemma --> Exploration["Exploration"]
    Dilemma --> Exploitation["Exploitation"]
    
    Exploration -->|"Tries new actions"| NewInfo["New Information"]
    Exploitation -->|"Uses known best actions"| Reward["Immediate Reward"]
    
    NewInfo -->|"May lead to"| BetterLong["Better Long-Term Strategy"]
    Reward -->|"Maximizes"| ShortTerm["Short-Term Return"]
    
    BetterLong -.->|"Eventually improves"| ShortTerm
```

### Common Exploration Strategies

1. **ε-greedy**: Choose the best-known action with probability 1-ε, and a random action with probability ε
2. **Boltzmann Exploration**: Select actions with probabilities based on their estimated values
3. **Optimistic Initialization**: Initialize value estimates optimistically to encourage exploration
4. **Upper Confidence Bound (UCB)**: Select actions based on their value and uncertainty
5. **Thompson Sampling**: Select actions based on randomly sampled estimates of their values

The balance between exploration and exploitation typically changes over time, with more exploration early and more exploitation later as the agent learns.

Sources: [docs/chapter1/chapter1.md:383-409](docs/chapter1/chapter1.md)

## Applications of Reinforcement Learning

Reinforcement learning has been successfully applied to a wide range of domains:

- **Games**: Chess, Go, Poker, video games (Atari, StarCraft)
- **Robotics**: Robot navigation, manipulation, locomotion
- **Control systems**: Industrial automation, resource management
- **Recommendation systems**: Content recommendation, ad placement
- **Finance**: Portfolio management, trading strategies
- **Healthcare**: Treatment recommendation, drug discovery
- **Energy management**: Power grid optimization, HVAC control
- **Autonomous vehicles**: Navigation, path planning

Notable successful applications include:

- DeepMind's AlphaGo beating world champion Lee Sedol in Go
- OpenAI's Dota 2 bot defeating professional players
- Robotics applications like Boston Dynamics' walking robots
- Autonomous helicopter flight control
- Data center cooling optimization

Sources: [docs/chapter1/chapter1.md:145-159](docs/chapter1/chapter1.md)

## Reinforcement Learning Implementation Environments

When implementing reinforcement learning algorithms, several standard environments and tools are commonly used for development and testing:

### OpenAI Gym

OpenAI Gym provides a standard API for reinforcement learning environments:

```python
import gym
env = gym.make("CartPole-v0")  # Create environment
observation = env.reset()      # Reset environment and get initial state
for _ in range(1000):
    env.render()               # Display the environment
    action = env.action_space.sample()  # Sample a random action
    observation, reward, done, info = env.step(action)  # Take action
    if done:
        observation = env.reset()  # Reset if episode is done
env.close()                    # Close the environment
```

Components of a Gym environment:
- `observation_space`: Defines the structure of observations
- `action_space`: Defines the structure of actions
- `reset()`: Resets the environment to an initial state
- `step(action)`: Takes an action and returns next observation, reward, done flag, and info

### Common RL Environment Types

1. **Classic Control Problems**:
   - CartPole-v0: Balance a pole on a moving cart
   - MountainCar-v0: Drive a car up a mountain
   - Acrobot-v1: Swing a two-link pendulum

2. **Atari Games**:
   - PongDeterministic-v4
   - BreakoutDeterministic-v4
   - SpaceInvadersDeterministic-v4

3. **Continuous Control**:
   - MuJoCo environments (Hopper, Walker, Ant)
   - PyBullet environments

4. **Custom Environments**:
   - Can be created by implementing the Gym interface

Sources: [docs/chapter1/chapter1.md:419-489](docs/chapter1/chapter1.md), [docs/chapter1/chapter1.md:489-636](docs/chapter1/chapter1.md)

## Summary

Reinforcement learning is a powerful paradigm for training agents to make sequential decisions. Key concepts include:

1. The agent-environment interaction loop
2. Markov decision processes as the mathematical framework
3. Value functions and policies for decision making
4. Bellman equations for relating current and future values
5. Various learning approaches (DP, MC, TD)
6. The exploration-exploitation dilemma
7. Different types of RL agents (value-based, policy-based, model-based, model-free)

The fundamentals covered in this page serve as the foundation for the more sophisticated algorithms discussed in the subsequent algorithm-specific pages.

Sources: [docs/chapter1/chapter1.md:641-658](docs/chapter1/chapter1.md)

---

# Page: Markov Decision Processes

# Markov Decision Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)
- [docs/errata.md](docs/errata.md)
- [docs/res/4-10.png](docs/res/4-10.png)
- [docs/res/4-11.png](docs/res/4-11.png)
- [docs/res/4-14.png](docs/res/4-14.png)
- [docs/res/4-19.png](docs/res/4-19.png)
- [docs/res/4-4.png](docs/res/4-4.png)
- [docs/res/9-4.png](docs/res/9-4.png)
- [docs/res/Markov_chain.png](docs/res/Markov_chain.png)

</details>



## Purpose and Scope

This page explains Markov Decision Processes (MDPs), the mathematical framework that underpins reinforcement learning algorithms. MDPs provide a formal way to model sequential decision-making problems where outcomes depend on both random processes and an agent's actions. Understanding MDPs is essential for working with any reinforcement learning algorithm in the Easy-RL codebase.

For practical implementations of algorithms that solve MDPs, see [Tabular Methods](#3.1), [Deep Q-Networks](#3.2), and other algorithm-specific pages.

## Markov Property

The foundation of MDPs is the **Markov property**, which states that the future depends only on the present state, not on the history of how the agent arrived at that state.

Formally, for a state sequence with history $h_t = \{s_1, s_2, s_3, ..., s_t\}$, the Markov property holds if:

$$p(s_{t+1} \mid s_t) = p(s_{t+1} \mid h_t)$$

This means that given the current state, the future is conditionally independent of the past.

Sources: [docs/chapter2/chapter2.md:11-17]()

## From Markov Chains to Markov Decision Processes

To understand MDPs, it helps to first understand the simpler concepts they build upon.

```mermaid
flowchart TD
    A["Markov Chain (MC)"] --> B["Markov Reward Process (MRP)"]
    B --> C["Markov Decision Process (MDP)"]
    A -- "Adds states and\ntransition probabilities" --> A
    B -- "Adds rewards\nand discount factor" --> B
    C -- "Adds actions\nand policies" --> C
```

### Markov Chains

A **Markov chain** is the simplest Markov process, consisting of:
- A set of states $S$
- A state transition matrix $P$ where $P(s'|s)$ gives the probability of transitioning from state $s$ to state $s'$

Markov chains are "passive" systems where transitions happen automatically according to fixed probabilities.

```mermaid
flowchart LR
    s1["s1"] --> |"0.1"| s1
    s1 --> |"0.2"| s2
    s1 --> |"0.7"| s4
    s2 --> |"0.4"| s1
    s2 --> |"0.2"| s2
    s2 --> |"0.4"| s3
    s3 --> |"0.3"| s2
    s3 --> |"0.5"| s3
    s3 --> |"0.2"| s4
    s4 --> |"0.3"| s2
    s4 --> |"0.2"| s3
    s4 --> |"0.5"| s4
```

Sources: [docs/chapter2/chapter2.md:19-44](), [docs/res/Markov_chain.png]()

### Markov Reward Processes

A **Markov reward process** (MRP) extends Markov chains by adding:
- A reward function $R(s)$ giving the expected reward for being in state $s$
- A discount factor $\gamma \in [0,1]$ determining how much future rewards are valued now

In an MRP, we define:

**Return**: The total discounted reward from time step $t$:
$$G_t = r_{t+1} + \gamma r_{t+2} + \gamma^2 r_{t+3} + ... + \gamma^{T-t-1}r_T$$

**State-value function**: The expected return starting from state $s$:
$$V(s) = \mathbb{E}[G_t|s_t=s]$$

**Bellman Equation**: The recursive relationship between state values:
$$V(s) = R(s) + \gamma \sum_{s' \in S}p(s'|s)V(s')$$

Sources: [docs/chapter2/chapter2.md:62-87](), [docs/chapter2/chapter2.md:111-123]()

## Markov Decision Processes

A **Markov decision process** (MDP) is a Markov reward process with decisions. It adds:
- A set of actions $A$
- Transition probabilities that depend on both state and action: $p(s'|s,a)$
- Rewards that depend on both state and action: $R(s,a)$
- Policies $\pi$ that define how actions are selected

```mermaid
flowchart TD
    subgraph "MDP Structure"
    State1["Current State (s)"] --> |"Action (a)"| Action
    Action --> |"Probability\np(s'|s,a)"| State2["Next State (s')"]
    State2 --> |"Reward r(s,a,s')"| Reward
    end

    subgraph "Agent Decision Process"
    StateObs["Observe State"] --> Policy["Policy π(a|s)"]
    Policy --> TakeAction["Take Action"]
    TakeAction --> StateObs
    end
```

Sources: [docs/chapter2/chapter2.md:294-322]()

### MDP Components

An MDP is formally defined as a tuple $(S, A, P, R, \gamma)$ where:
- $S$ is a finite set of states
- $A$ is a finite set of actions
- $P$ is a state transition probability matrix: $P(s'|s,a)$
- $R$ is a reward function: $R(s,a)$
- $\gamma$ is a discount factor: $\gamma \in [0,1]$

Sources: [docs/chapter2/chapter2.md:294-313]()

### Value Functions in MDPs

In MDPs, we have two types of value functions:

**State-value function** for policy $\pi$:
$$V_{\pi}(s) = \mathbb{E}_{\pi}\left[G_t|s_t=s\right]$$

**Action-value function** (Q-function) for policy $\pi$:
$$Q_{\pi}(s,a) = \mathbb{E}_{\pi}\left[G_t|s_t=s,a_t=a\right]$$

These functions can be related:
$$V_{\pi}(s) = \sum_{a \in A} \pi(a|s)Q_{\pi}(s,a)$$
$$Q_{\pi}(s,a) = R(s,a) + \gamma \sum_{s' \in S}p(s'|s,a)V_{\pi}(s')$$

Sources: [docs/chapter2/chapter2.md:329-347]()

### Bellman Expectation Equations

The Bellman expectation equations describe the recursive relationship between value functions:

For state-value function:
$$V_{\pi}(s) = \sum_{a \in A} \pi(a|s)\left(R(s,a) + \gamma \sum_{s' \in S}p(s'|s,a)V_{\pi}(s')\right)$$

For action-value function:
$$Q_{\pi}(s,a) = R(s,a) + \gamma \sum_{s' \in S}p(s'|s,a)\sum_{a' \in A}\pi(a'|s')Q_{\pi}(s',a')$$

```mermaid
flowchart TD
    subgraph "Bellman Expectation Equation (State-Value)"
        S["State s"] --> |"π(a₁|s)"| A1["Action a₁"]
        S --> |"π(a₂|s)"| A2["Action a₂"]
        S --> |"π(aₙ|s)"| AN["Action aₙ"]
        
        A1 --> |"p(s'₁|s,a₁)"| S11["State s'₁"]
        A1 --> |"p(s'₂|s,a₁)"| S12["State s'₂"]
        A1 --> |"p(s'ₘ|s,a₁)"| S1M["State s'ₘ"]
        
        A2 --> |"p(s'₁|s,a₂)"| S21["State s'₁"]
        A2 --> |"p(s'₂|s,a₂)"| S22["State s'₂"]
        A2 --> |"p(s'ₘ|s,a₂)"| S2M["State s'ₘ"]
        
        AN --> |"p(s'₁|s,aₙ)"| SN1["State s'₁"]
        AN --> |"p(s'₂|s,aₙ)"| SN2["State s'₂"]
        AN --> |"p(s'ₘ|s,aₙ)"| SNM["State s'ₘ"]
    end
```

Sources: [docs/chapter2/chapter2.md:360-402]()

### Optimal Value Functions and Policies

The goal in an MDP is to find the optimal policy $\pi_*$ that maximizes the value function. This leads to:

**Optimal state-value function**:
$$V_*(s) = \max_{\pi}V_{\pi}(s)$$

**Optimal action-value function**:
$$Q_*(s,a) = \max_{\pi}Q_{\pi}(s,a)$$

**Optimal policy**:
$$\pi_*(a|s) = \begin{cases} 
1 & \text{if } a = \arg\max_{a'} Q_*(s,a') \\
0 & \text{otherwise}
\end{cases}$$

Sources: [docs/chapter2/chapter2.md:458-478]()

### Bellman Optimality Equations

The Bellman optimality equations describe the recursive relationship for optimal value functions:

For optimal state-value function:
$$V_*(s) = \max_a\left(R(s,a) + \gamma \sum_{s' \in S}p(s'|s,a)V_*(s')\right)$$

For optimal action-value function:
$$Q_*(s,a) = R(s,a) + \gamma \sum_{s' \in S}p(s'|s,a)\max_{a'}Q_*(s',a')$$

```mermaid
flowchart TD
    subgraph "Bellman Optimality Equation (Value Iteration)"
        S["State s"] --> |"max over actions"| A["Best Action"]
        A --> |"p(s'₁|s,a)"| S1["State s'₁: V*(s'₁)"]
        A --> |"p(s'₂|s,a)"| S2["State s'₂: V*(s'₂)"]
        A --> |"p(s'ₙ|s,a)"| SN["State s'ₙ: V*(s'ₙ)"]
    end
```

Sources: [docs/chapter2/chapter2.md:479-484]()

## Solving MDPs

There are several approaches to solving MDPs:

### Dynamic Programming

When the MDP model (transition probabilities and rewards) is completely known, we can use dynamic programming methods:

1. **Policy Evaluation**: Computing the value function for a given policy
2. **Policy Improvement**: Improving a policy by making it greedy with respect to its value function
3. **Policy Iteration**: Alternating between policy evaluation and policy improvement until convergence
4. **Value Iteration**: Directly finding the optimal value function by iteratively applying Bellman optimality updates

```mermaid
flowchart TD
    subgraph "Policy Iteration"
        Init["Initialize π"] --> Eval["Policy Evaluation: Compute Vπ"]
        Eval --> Improve["Policy Improvement: π' = greedy(Vπ)"]
        Improve --> Stable{"π' = π?"}
        Stable -->|"No"| Update["π ← π'"]
        Update --> Eval
        Stable -->|"Yes"| Done["Return π* = π"]
    end
```

```mermaid
flowchart TD
    subgraph "Value Iteration"
        Init["Initialize V"] --> Update["Bellman Optimality Update: \nV(s) ← max_a(R(s,a) + γ∑P(s'|s,a)V(s'))"]
        Update --> Converge{"Converged?"}
        Converge -->|"No"| Update
        Converge -->|"Yes"| Extract["Extract Policy: \nπ(s) = argmax_a(R(s,a) + γ∑P(s'|s,a)V(s'))"]
        Extract --> Done["Return π*"]
    end
```

Sources: [docs/chapter2/chapter2.md:524-573]()

### Reinforcement Learning Methods

When the MDP model is unknown, reinforcement learning algorithms can be used:

1. **Model-based RL**: First learn the MDP model, then solve using dynamic programming
2. **Model-free RL**: Learn the optimal policy or value function directly from experience
   - **Monte Carlo methods**: Learn from complete episodes of experience
   - **Temporal Difference methods** (e.g., Q-learning, SARSA): Learn from partial episodes using bootstrapping
   - **Policy Gradient methods**: Directly optimize policy parameters

These methods are covered in detail in other pages of the wiki.

Sources: [docs/chapter3/chapter3.md:19-37]()

## Relationship to Reinforcement Learning

MDPs provide the theoretical foundation for reinforcement learning. Reinforcement learning algorithms are designed to solve MDPs in situations where:

1. The complete model of the environment is not known
2. The state space is too large for exact solution methods
3. The agent must learn from experience rather than prior knowledge

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Framework"
        Agent["Agent\n(Policy/Value Function)"] --> |"Action a_t"| Environment["Environment\n(MDP)"]
        Environment --> |"State s_{t+1}\nReward r_{t+1}"| Agent
    end
```

Sources: [docs/chapter1/chapter1.md:1-9]()

## Practical Considerations

When implementing MDP-based algorithms in Easy-RL:

1. **State representation**: States need to be represented in a way that satisfies the Markov property
2. **Reward design**: The reward function should reflect the task objectives
3. **Discount factor selection**: The discount factor affects the time horizon considered by the agent
4. **Exploration vs. exploitation**: Balancing exploring new states and exploiting known high-value states

## Summary

Markov Decision Processes form the mathematical foundation of reinforcement learning by providing a formal framework for sequential decision-making under uncertainty. By understanding MDPs, you can better comprehend how reinforcement learning algorithms in Easy-RL work and how to apply them to new problems.

The next step after understanding MDPs is to explore the algorithms for solving them, such as Q-learning, SARSA, and policy gradients, which are covered in subsequent wiki pages.

---

# Page: Value Functions and Policies

# Value Functions and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)
- [docs/errata.md](docs/errata.md)
- [docs/res/4-10.png](docs/res/4-10.png)
- [docs/res/4-11.png](docs/res/4-11.png)
- [docs/res/4-14.png](docs/res/4-14.png)
- [docs/res/4-19.png](docs/res/4-19.png)
- [docs/res/4-4.png](docs/res/4-4.png)
- [docs/res/9-4.png](docs/res/9-4.png)
- [docs/res/Markov_chain.png](docs/res/Markov_chain.png)

</details>



Value functions and policies are fundamental concepts in reinforcement learning that help agents evaluate states and actions, and guide their decision-making processes. Value functions tell us how good it is for an agent to be in a given state or to take a specific action in a state, while policies define how the agent should behave in different situations. Together, they form the core of how reinforcement learning agents learn to make decisions in complex environments.

This page explains what value functions and policies are, how they relate to each other, and how they help agents learn optimal behaviors. For discussion of Markov Decision Processes (the mathematical framework underlying these concepts), see [Markov Decision Processes](#2.1).

## Value Functions

Value functions estimate the expected cumulative reward an agent can obtain from a given state (or state-action pair) when following a particular policy. They serve as the agent's prediction of future rewards.

### Types of Value Functions

There are two main types of value functions:

1. **State Value Function (V-function)**: Estimates how good it is to be in a particular state when following a policy π.
2. **Action Value Function (Q-function)**: Estimates how good it is to take a specific action in a given state when following a policy π.

```mermaid
graph TD
    subgraph "Value Functions"
        V["State Value Function V(s)"]
        Q["Action Value Function Q(s,a)"]
    end
    
    V -->|"Estimates value of"| S["Being in state s"]
    Q -->|"Estimates value of"| SA["Taking action a in state s"]
    
    S -->|"Averaged over all actions according to"| POL["Policy π"]
    SA -->|"Then following"| POL
```

Sources: docs/chapter2/chapter2.md, docs/chapter1/chapter1.md

### State Value Function

The state value function for a policy π is defined as the expected return when starting in state s and following policy π thereafter:

$$V_{\pi}(s) = \mathbb{E}_{\pi}[G_t | s_t = s] = \mathbb{E}_{\pi}[\sum_{k=0}^{\infty} \gamma^k r_{t+k+1} | s_t = s]$$

Where:
- $G_t$ is the return (sum of discounted rewards)
- $\gamma$ is the discount factor (between 0 and 1)
- $r_{t+k+1}$ are future rewards
- The expectation $\mathbb{E}_{\pi}$ is over the distribution of possible future trajectories when following policy π

Sources: docs/chapter2/chapter2.md:36-67, docs/chapter1/chapter1.md:251-262

### Action Value Function (Q-function)

The action value function (or Q-function) for a policy π is defined as the expected return when taking action a in state s and then following policy π:

$$Q_{\pi}(s, a) = \mathbb{E}_{\pi}[G_t | s_t = s, a_t = a] = \mathbb{E}_{\pi}[\sum_{k=0}^{\infty} \gamma^k r_{t+k+1} | s_t = s, a_t = a]$$

Q-functions are particularly useful for action selection, as they directly evaluate which actions are better in a given state.

Sources: docs/chapter2/chapter2.md:337-346, docs/chapter1/chapter1.md:259-263

### Relationship Between V and Q Functions

The state value function and action value function are related by:

$$V_{\pi}(s) = \sum_{a \in A} \pi(a|s) Q_{\pi}(s,a)$$

This equation shows that the value of a state is the expected value of the action values, where the expectation is taken according to the policy probabilities.

Sources: docs/chapter2/chapter2.md:345-346, docs/chapter2/chapter2.md:377-378

### Bellman Equations

Bellman equations provide a recursive relationship between the value of a state and the values of its successor states. They are the foundation for many reinforcement learning algorithms.

**Bellman Equation for State Value Function:**

$$V_{\pi}(s) = \sum_{a \in A} \pi(a|s) \left(R(s,a) + \gamma \sum_{s' \in S} p(s'|s,a) V_{\pi}(s')\right)$$

**Bellman Equation for Action Value Function:**

$$Q_{\pi}(s,a) = R(s,a) + \gamma \sum_{s' \in S} p(s'|s,a) \sum_{a' \in A} \pi(a'|s') Q_{\pi}(s',a')$$

```mermaid
graph TD
    subgraph "Bellman Equation Structure"
        Current["Current Value"] --> Sum["= Immediate Reward + Discounted Future Value"]
    end
    
    subgraph "State Value Function"
        Vs["V(s)"] --> ImmRs["R(s,a) (Immediate Reward)"]
        Vs --> DiscVs["γ·V(s') (Discounted Future Value)"]
    end
    
    subgraph "Action Value Function"
        Qsa["Q(s,a)"] --> ImmRsa["R(s,a) (Immediate Reward)"]
        Qsa --> DiscQsa["γ·Q(s',a') (Discounted Future Value)"]
    end
```

Sources: docs/chapter2/chapter2.md:112-140, docs/chapter2/chapter2.md:361-388

## Policies

A policy defines the agent's behavior by specifying what action to take in each state. It is a mapping from states to actions (or probabilities of actions).

### Types of Policies

Policies come in two main forms:

1. **Deterministic Policy**: Directly maps each state to a specific action: $\pi(s) = a$
2. **Stochastic Policy**: Maps each state to a probability distribution over actions: $\pi(a|s) = P(a_t = a | s_t = s)$

```mermaid
graph TD
    subgraph "Policy Types"
        Det["Deterministic Policy π(s)→a"]
        Stoch["Stochastic Policy π(a|s)"]
    end
    
    State["State s"] --> Det
    State --> Stoch
    
    Det --> SingleAction["Single Action a"]
    Stoch --> ActionDist["Probability Distribution over Actions"]
    
    ActionDist --> Action1["P(a1|s)"]
    ActionDist --> Action2["P(a2|s)"]
    ActionDist --> ActionN["P(an|s)"]
```

Sources: docs/chapter2/chapter2.md:303-309, docs/chapter1/chapter1.md:232-238

### Policy Representation

Policies can be represented in various ways:

1. **Tabular representation**: For small, discrete state and action spaces
2. **Function approximation**: For large or continuous spaces (often using neural networks)

In deep reinforcement learning, policies are often represented as neural networks that take state information as input and output either:
- A single action (deterministic policy)
- A probability distribution over actions (stochastic policy)

Sources: docs/chapter4/chapter4.md:1-16, docs/chapter3/chapter3.md:70-76

### Optimal Policy

An optimal policy π* is one that maximizes the expected return from all states:

$$\pi^* = \arg\max_\pi V_\pi(s)$$

For any Markov Decision Process, there exists at least one optimal policy that is better than or equal to all other policies.

Sources: docs/chapter2/chapter2.md:474-494

## Relationship Between Value Functions and Policies

Value functions and policies have an interdependent relationship in reinforcement learning. The value function is defined with respect to a specific policy, while improved policies can be derived from value functions.

```mermaid
graph TD
    subgraph "Policy Evaluation and Improvement Cycle"
        Policy["Policy π"] -->|"Evaluate"| Value["Value Functions Vπ, Qπ"]
        Value -->|"Improve"| BetterPolicy["Better Policy π'"]
        BetterPolicy -->|"Evaluate again"| Policy
    end
```

Sources: docs/chapter2/chapter2.md:470-494, docs/chapter6/chapter6.md:12-30

### Policy Evaluation

Policy evaluation is the process of calculating the value function for a given policy. It answers the question: "How good is this policy?"

For state value functions, this involves solving the Bellman expectation equation, often through iterative methods:

$$V_{k+1}(s) = \sum_{a} \pi(a|s) \left(R(s,a) + \gamma \sum_{s'} p(s'|s,a) V_k(s')\right)$$

Sources: docs/chapter2/chapter2.md:394-419, docs/chapter3/chapter3.md:138-162

### Policy Improvement

Policy improvement uses the evaluated value function to create a better policy. A common approach is to act greedily with respect to the value function:

$$\pi'(s) = \arg\max_a Q_\pi(s,a)$$

This creates a new policy that is guaranteed to be at least as good as the original policy.

Sources: docs/chapter2/chapter2.md:420-432, docs/chapter3/chapter3.md:331-351

### Policy Iteration

Policy iteration is a process that alternates between policy evaluation and policy improvement:

1. Start with an initial policy π
2. Evaluate the policy to get Vπ
3. Improve the policy using Vπ to get π'
4. Set π = π' and repeat until convergence

This process is guaranteed to converge to the optimal policy.

```mermaid
graph LR
    subgraph "Policy Iteration"
        Init["Initial Policy π0"] --> Eval["Policy Evaluation (Compute Vπ)"]
        Eval --> Improve["Policy Improvement (π' greedy w.r.t. Vπ)"]
        Improve --> Converge{"Converged?"}
        Converge -->|"No"| Update["π = π'"]
        Update --> Eval
        Converge -->|"Yes"| Optimal["Optimal Policy π*"]
    end
```

Sources: docs/chapter2/chapter2.md:433-468, docs/chapter3/chapter3.md:378-400

## Value Function and Policy Representation

In practice, value functions and policies need to be represented computationally. The choice of representation depends on the size and nature of the state and action spaces.

### Tabular Representation

For small, discrete state and action spaces, value functions and policies can be represented as tables:

| State | V(s) | Q(s,a1) | Q(s,a2) | ... | π(a1\|s) | π(a2\|s) | ... |
|-------|------|---------|---------|-----|---------|---------|-----|
| s1    | 0.8  | 0.7     | 0.9     | ... | 0.3     | 0.7     | ... |
| s2    | 0.5  | 0.6     | 0.4     | ... | 0.8     | 0.2     | ... |
| ...   | ...  | ...     | ...     | ... | ...     | ...     | ... |

Sources: docs/chapter3/chapter3.md:67-128

### Function Approximation

For large or continuous state spaces, value functions and policies can be approximated using function approximators such as neural networks:

```mermaid
graph LR
    subgraph "Value Function Approximation"
        InputState["State s"] --> NeuralNetwork["Neural Network with parameters θ"]
        NeuralNetwork --> ValueOutput["V(s) or Q(s,a)"]
    end
    
    subgraph "Policy Function Approximation"
        InputState2["State s"] --> PolicyNetwork["Neural Network with parameters φ"]
        PolicyNetwork --> PolicyOutput["π(a|s) (Action Probabilities)"]
    end
```

Deep Q-Networks (DQN) use neural networks to approximate Q-values, while policy gradient methods use neural networks to represent policies directly.

Sources: docs/chapter6/chapter6.md:1-20, docs/chapter4/chapter4.md:1-27

## Deep Reinforcement Learning Applications

In deep reinforcement learning, neural networks are used to represent value functions and policies for complex tasks with high-dimensional state spaces.

### Value-Based Methods

Deep Q-Networks (DQN) approximate the Q-function using neural networks:

$$Q(s,a;\theta) \approx Q^*(s,a)$$

Where θ are the parameters of the neural network.

The network is trained by minimizing the loss:

$$L(\theta) = \mathbb{E}[(r + \gamma \max_{a'} Q(s',a';\theta^-) - Q(s,a;\theta))^2]$$

Where θ- represents the parameters of a target network that is periodically updated with the current parameters θ.

Sources: docs/chapter6/chapter6.md:10-30, docs/chapter7/chapter7.md:1-5

### Policy-Based Methods

Policy gradient methods directly optimize a parameterized policy:

$$\nabla_\theta J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}[\sum_t \nabla_\theta \log \pi_\theta(a_t|s_t) R_t]$$

Where J(θ) is the expected return and τ is a trajectory sampled according to policy π_θ.

```mermaid
graph TD
    subgraph "Deep RL Methods"
        VB["Value-Based Methods"]
        PB["Policy-Based Methods"]
        AC["Actor-Critic Methods"]
    end
    
    VB -->|"Approximate"| Q["Q-function Q(s,a)"]
    Q -->|"Derive"| Policy["Greedy Policy π(s)"]
    
    PB -->|"Directly optimize"| PPolicy["Policy π(a|s)"]
    
    AC -->|"Combine"| Both["Policy (Actor) and Value Function (Critic)"]
```

Sources: docs/chapter4/chapter4.md:1-40, docs/chapter5/chapter5.md:1-10

### Actor-Critic Methods

Actor-Critic methods combine policy-based and value-based approaches by maintaining both a policy (actor) and a value function (critic):

- Actor: Updates the policy parameters in the direction suggested by the critic
- Critic: Evaluates the current policy by estimating the value function

Popular algorithms include Advantage Actor-Critic (A2C), Proximal Policy Optimization (PPO), and Deep Deterministic Policy Gradient (DDPG).

Sources: docs/chapter5/chapter5.md:2-10

## Summary

Value functions and policies are the building blocks of reinforcement learning algorithms:

1. **Value Functions**:
   - Estimate expected future rewards
   - Include state value functions V(s) and action value functions Q(s,a)
   - Are defined with respect to a specific policy

2. **Policies**:
   - Define the agent's behavior
   - Can be deterministic or stochastic
   - Can be represented as tables or function approximators

3. **Relationship**:
   - Value functions evaluate policies
   - Policies can be improved based on value functions
   - Alternating between evaluation and improvement leads to optimal policies

4. **Implementation**:
   - For simple problems: tabular representations
   - For complex problems: function approximation with neural networks

Understanding these concepts is essential for grasping more advanced reinforcement learning algorithms and their applications.

Sources: docs/chapter1/chapter1.md:223-262, docs/chapter2/chapter2.md:330-390

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)
- [notebooks/A2C.ipynb](notebooks/A2C.ipynb)
- [notebooks/DDPG.ipynb](notebooks/DDPG.ipynb)
- [notebooks/DQN.ipynb](notebooks/DQN.ipynb)
- [notebooks/DoubleDQN.ipynb](notebooks/DoubleDQN.ipynb)
- [notebooks/DuelingDQN.ipynb](notebooks/DuelingDQN.ipynb)
- [notebooks/MonteCarlo.ipynb](notebooks/MonteCarlo.ipynb)
- [notebooks/NoisyDQN.ipynb](notebooks/NoisyDQN.ipynb)
- [notebooks/PER_DQN.ipynb](notebooks/PER_DQN.ipynb)
- [notebooks/PPO.ipynb](notebooks/PPO.ipynb)
- [notebooks/PolicyGradient.ipynb](notebooks/PolicyGradient.ipynb)
- [notebooks/common/multiprocessing_env.py](notebooks/common/multiprocessing_env.py)

</details>



## Purpose and Scope

This document provides an overview of reinforcement learning algorithms implemented in the EasyRL repository. It explains the taxonomy of reinforcement learning algorithms, describes their key principles, and provides information about their implementation. The focus is on both fundamental tabular methods and advanced deep reinforcement learning techniques.

For information about reinforcement learning fundamentals, please refer to [Reinforcement Learning Fundamentals](#2). For details on practical implementations of these algorithms, see [Practical Implementations](#4).

## Taxonomy of Reinforcement Learning Algorithms

Reinforcement learning algorithms can be classified along several dimensions:

```mermaid
flowchart TD
    RL["Reinforcement Learning\nAlgorithms"]
    RL --> ValueBased["Value-Based Methods"]
    RL --> PolicyBased["Policy-Based Methods"]
    RL --> ActorCritic["Actor-Critic Methods"]
    
    ValueBased --> Tabular["Tabular Methods"]
    ValueBased --> Function["Function Approximation"]
    
    Tabular --> MC["Monte Carlo"]
    Tabular --> TD["Temporal Difference"]
    Tabular --> DP["Dynamic Programming"]
    
    TD --> QL["Q-Learning"]
    TD --> SARSA["SARSA"]
    
    Function --> DQN["Deep Q-Network"]
    Function --> DoubleDQN["Double DQN"]
    Function --> DuelingDQN["Dueling DQN"]
    
    PolicyBased --> REINFORCE["REINFORCE"]
    PolicyBased --> PG["Policy Gradient"]
    
    ActorCritic --> A2C["Advantage Actor-Critic"]
    ActorCritic --> PPO["Proximal Policy Optimization"]
    
    RL --> ModelFree["Model-Free"]
    RL --> ModelBased["Model-Based"]
    
    ModelFree --> OnPolicy["On-Policy"]
    ModelFree --> OffPolicy["Off-Policy"]
    
    OnPolicy --> SARSA
    OnPolicy --> MC
    
    OffPolicy --> QL
    OffPolicy --> DQN
```

**Reinforcement Learning Algorithm Taxonomy**

Sources: [docs/chapter1/chapter1.md:324-370](). [docs/chapter2/chapter2.md:15-61](). [docs/chapter3/chapter3.md:316-322]().

### Value-Based vs Policy-Based vs Actor-Critic Methods

- **Value-Based Methods**: Learn a value function that predicts how good a state or state-action pair is. Examples include Q-learning and DQN.
- **Policy-Based Methods**: Directly learn the policy that maps states to actions. Examples include REINFORCE and Policy Gradient.
- **Actor-Critic Methods**: Combine both policy-based and value-based approaches. Examples include A2C and PPO.

### Model-Based vs Model-Free Methods

- **Model-Based Methods**: Build a model of the environment and use it for planning.
- **Model-Free Methods**: Learn directly from experience without explicitly modeling the environment. Most algorithms in this repository are model-free.

Sources: [docs/chapter1/chapter1.md:316-347](). [docs/chapter3/chapter3.md:18-38]().

## Tabular Methods

Tabular methods are the simplest form of reinforcement learning algorithms where the state and action spaces are small enough that value functions can be represented as tables. These methods form the foundation of reinforcement learning theory.

### Q-Learning

Q-Learning is an off-policy temporal difference learning algorithm that learns the action-value function Q(s,a).

```mermaid
flowchart LR
    Start["Start"] --> Initialize["Initialize Q(s,a)"]
    Initialize --> Observe["Observe state s"]
    Observe --> SelectAction["Select action a using\nε-greedy policy"]
    SelectAction --> TakeAction["Take action a\nObserve r, s'"]
    TakeAction --> UpdateQ["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]"]
    UpdateQ --> Update["s ← s'"]
    Update --> CheckTermination{"Is episode\nterminated?"}
    CheckTermination -- "No" --> SelectAction
    CheckTermination -- "Yes" --> End["End"]
```

**Q-Learning Algorithm Flow**

Key characteristics:
- Off-policy: Learns about the optimal policy while following an exploration policy
- Uses maximum Q-value for next state in the update rule
- Guaranteed to converge to the optimal action-value function

Sources: [docs/chapter3/chapter3.md:260-316](). [docs/chapter1/chapter1.md:263-278]().

### SARSA

SARSA (State-Action-Reward-State-Action) is an on-policy temporal difference learning algorithm.

```mermaid
flowchart LR
    Start["Start"] --> Initialize["Initialize Q(s,a)"]
    Initialize --> Observe["Observe state s"]
    Observe --> SelectAction["Select action a using\nε-greedy policy"]
    SelectAction --> TakeAction["Take action a\nObserve r, s'"]
    TakeAction --> SelectNextAction["Select action a' for s'\nusing ε-greedy policy"]
    SelectNextAction --> UpdateQ["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]"]
    UpdateQ --> Update["s ← s'\na ← a'"]
    Update --> CheckTermination{"Is episode\nterminated?"}
    CheckTermination -- "No" --> TakeAction
    CheckTermination -- "Yes" --> End["End"]
```

**SARSA Algorithm Flow**

Key characteristics:
- On-policy: Learns about the policy being followed
- Uses the Q-value of the actually selected next action in the update rule
- More conservative than Q-learning in some environments

Sources: [docs/chapter3/chapter3.md:260-316]().

### Monte Carlo Methods

Monte Carlo methods learn from complete episodes of experience.

Key characteristics:
- Learn from complete episodes (no bootstrapping)
- Updates are based on actual returns
- Simple conceptually but require complete episodes
- Can handle environments with unknown dynamics

The update rule for Monte Carlo methods is:

V(s) ← V(s) + α[G - V(s)]

where G is the actual return (sum of rewards) from state s to the end of the episode.

Sources: [docs/chapter3/chapter3.md:143-213](). [docs/chapter2/chapter2.md:252-262]().

### Temporal Difference Learning

Temporal Difference (TD) learning combines ideas from Monte Carlo and dynamic programming.

Key characteristics:
- Learn from partial episodes (bootstrapping)
- Updates are based on estimated returns
- More efficient than Monte Carlo methods
- Works in continuing environments

The update rule for TD learning (specifically TD(0)) is:

V(s) ← V(s) + α[r + γV(s') - V(s)]

Sources: [docs/chapter3/chapter3.md:234-257](). [docs/chapter2/chapter2.md:250-270]().

## Q Table Representation

The Q table is a fundamental structure in tabular reinforcement learning, particularly for algorithms like Q-learning and SARSA.

```mermaid
flowchart TD
    Qt["Q Table"] --> States["States (rows)"]
    Qt --> Actions["Actions (columns)"]
    Qt --> Values["Q-Values (cell contents)"]
    
    subgraph "Example Q Table"
        direction TB
        S1["State 1"] --- A1["Action 1: Q(s1,a1)"]
        S1 --- A2["Action 2: Q(s1,a2)"]
        S1 --- A3["Action 3: Q(s1,a3)"]
        S2["State 2"] --- A4["Action 1: Q(s2,a1)"]
        S2 --- A5["Action 2: Q(s2,a2)"]
        S2 --- A6["Action 3: Q(s2,a3)"]
    end
```

**Q Table Structure**

The Q table stores the expected future rewards for each state-action pair. The agent uses this table to select actions that maximize expected future rewards.

Sources: [docs/chapter3/chapter3.md:67-91]().

## Deep Reinforcement Learning Algorithms

Deep reinforcement learning combines reinforcement learning with deep neural networks to handle high-dimensional state spaces.

### Deep Q-Network (DQN)

DQN extends Q-learning by using a neural network to approximate the Q-function.

```mermaid
flowchart TB
    subgraph "DQN Architecture"
        direction TB
        Input["Input State"] --> NN["Deep Neural Network"]
        NN --> QValues["Q-Values for Actions"]
        QValues --> ActionSelection["Action Selection\n(ε-greedy)"]
    end
    
    subgraph "Training Process"
        direction TB
        Experience["Experience\n(s, a, r, s')"] --> Store["Store in\nReplay Buffer"]
        Store --> Sample["Sample Batch"]
        Sample --> ComputeTarget["Compute Target:\nr + γ·max_a' Q(s',a'; θ-)"]
        ComputeTarget --> Loss["Compute Loss:\n(Target - Q(s,a; θ))²"]
        Loss --> UpdateNetwork["Update Network\nParameters θ"]
        UpdateNetwork --> UpdateTarget["Periodically Update\nTarget Network θ-"]
    end
```

**DQN Architecture and Training Process**

Key innovations in DQN:
1. **Experience Replay**: Stores experiences in a replay buffer and samples randomly to break correlations between consecutive samples
2. **Target Network**: Uses a separate network for generating targets to improve stability
3. **Deep Neural Network**: Employs a deep neural network to approximate the Q-function

Sources: [docs/chapter6/chapter6.md:1-24](). [docs/chapter6/chapter6.md:145-172]().

### Double DQN (DDQN)

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection and evaluation.

The target calculation in Double DQN is:
```
y_j = r_j + γ·Q(s', argmax_a Q(s', a; θ); θ-)
```

Instead of:
```
y_j = r_j + γ·max_a Q(s', a; θ-)
```

This reduces the overestimation of Q-values and improves performance.

Sources: [docs/chapter7/chapter7.md:1-54](). [notebooks/DoubleDQN.ipynb]().

### Policy Gradient Methods

Policy gradient methods directly optimize the policy without using a value function as an intermediary.

```mermaid
flowchart TB
    subgraph "Policy Gradient Architecture"
        direction TB
        Input["Input State"] --> PolicyNetwork["Policy Network\nπ(a|s; θ)"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ActionProbabilities --> SampleAction["Sample Action"]
    end
    
    subgraph "REINFORCE Algorithm"
        direction TB
        CollectTrajectories["Collect Trajectories\nunder policy π"] --> ComputeReturns["Compute Returns\nG_t"]
        ComputeReturns --> UpdatePolicy["Update Policy:\nθ ← θ + α·G_t·∇θlog π(a_t|s_t; θ)"]
    end
```

**Policy Gradient Architecture and REINFORCE Algorithm**

Key characteristics:
- Directly optimize the policy without requiring a value function
- Can naturally handle continuous action spaces
- Often have high variance in gradient estimates
- Can incorporate baseline functions to reduce variance

Sources: [docs/chapter4/chapter4.md:1-74](). [docs/chapter4/chapter4.md:75-160]().

### Proximal Policy Optimization (PPO)

PPO is a policy gradient method that aims to improve training stability by limiting the size of policy updates.

```mermaid
flowchart TB
    subgraph "PPO Architecture"
        direction TB
        Input["Input State"] --> PolicyNetwork["Policy Network\nπ(a|s; θ)"]
        Input --> ValueNetwork["Value Network\nV(s; φ)"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ValueNetwork --> StateValue["State Value"]
    end
    
    subgraph "PPO Algorithm"
        direction TB
        CollectData["Collect Data\nunder policy π_θ_old"] --> ComputeAdvantage["Compute Advantage\nEstimates A_t"]
        ComputeAdvantage --> OptimizeClipped["Optimize Clipped\nSurrogate Objective"]
        OptimizeClipped --> UpdatePolicy["Update Policy\nand Value Function"]
    end
```

**PPO Architecture and Algorithm**

Key characteristics:
- Uses clipped probability ratio to constrain policy updates
- Stable and reliable performance across various tasks
- Strikes a balance between sample complexity and implementation simplicity
- Often uses a shared network for both policy and value functions

The clipped surrogate objective in PPO is:
```
L^CLIP(θ) = E_t[min(r_t(θ)·A_t, clip(r_t(θ), 1-ε, 1+ε)·A_t)]
```

where r_t(θ) is the probability ratio r_t(θ) = π_θ(a_t|s_t) / π_θ_old(a_t|s_t)

Sources: [docs/chapter5/chapter5.md:1-87](). [docs/chapter5/chapter5.md:88-173]().

### Actor-Critic Methods

Actor-Critic methods combine policy-based (actor) and value-based (critic) approaches.

```mermaid
flowchart TB
    subgraph "Actor-Critic Architecture"
        direction TB
        Input["Input State"] --> Actor["Actor (Policy Network)\nπ(a|s; θ)"]
        Input --> Critic["Critic (Value Network)\nV(s; w)"]
        Actor --> ActionProbabilities["Action Probabilities"]
        Critic --> StateValue["State Value"]
        ActionProbabilities --> SampleAction["Sample Action"]
        StateValue --> ComputeTDError["Compute TD Error:\nδ = r + γV(s'; w) - V(s; w)"]
        ComputeTDError --> UpdateActor["Update Actor:\nθ ← θ + α·δ·∇θlog π(a|s; θ)"]
        ComputeTDError --> UpdateCritic["Update Critic:\nw ← w + β·δ·∇wV(s; w)"]
    end
```

**Actor-Critic Architecture**

Key characteristics:
- Combines policy optimization with value function approximation
- Reduces variance in policy gradient estimates
- Can be on-policy or off-policy
- Often more sample-efficient than pure policy gradient methods

Sources: [docs/chapter1/chapter1.md:311-314](). [notebooks/A2C.ipynb]().

## Implementation Examples

The repository contains several notebook implementations of reinforcement learning algorithms:

1. **DQN**: Basic implementation of Deep Q-Network
   - File: [notebooks/DQN.ipynb]()

2. **Double DQN**: Implementation of Double DQN to address overestimation bias
   - File: [notebooks/DoubleDQN.ipynb]()

3. **A2C (Advantage Actor-Critic)**: Implementation of the A2C algorithm
   - File: [notebooks/A2C.ipynb]()

Additionally, the repository includes example code for simple environments like the Mountain Car problem:
   - File: [docs/chapter1/RL_example.py:5-37]()

Sources: [notebooks/DQN.ipynb](). [notebooks/DoubleDQN.ipynb](). [notebooks/A2C.ipynb](). [docs/chapter1/RL_example.py]().

## Comparison of Algorithms

Here's a comparative analysis of the major reinforcement learning algorithms covered in this repository:

| Algorithm | Type | On/Off-Policy | Continuous Actions | Sample Efficiency | Stability | Key Advantage |
|-----------|------|---------------|-------------------|-------------------|-----------|--------------|
| Q-Learning | Value-Based | Off-Policy | No | Medium | Medium | Simple implementation |
| SARSA | Value-Based | On-Policy | No | Medium | High | Safety in training |
| DQN | Value-Based | Off-Policy | No | Medium | Medium | Handles complex states |
| Double DQN | Value-Based | Off-Policy | No | Medium | High | Reduces overestimation |
| Policy Gradient | Policy-Based | On-Policy | Yes | Low | Low | Handles continuous actions |
| PPO | Policy-Based | On-Policy | Yes | High | High | Stable training |
| A2C | Actor-Critic | On-Policy | Yes | Medium | Medium | Good balance of stability and efficiency |

Sources: [docs/chapter1/chapter1.md:316-347](). [docs/chapter3/chapter3.md:302-321](). [docs/chapter6/chapter6.md:1-24](). [docs/chapter7/chapter7.md:1-54]().

## Learning Resources

The repository provides a structured approach to learning reinforcement learning algorithms:

1. Start with understanding the fundamentals of reinforcement learning (Chapter 1)
2. Learn about Markov Decision Processes (Chapter 2)
3. Study tabular methods (Chapter 3)
4. Progress to policy gradient methods (Chapter 4)
5. Explore PPO (Chapter 5)
6. Learn about DQN (Chapter 6)
7. Study advanced DQN techniques (Chapter 7)

Each chapter includes theoretical explanations, mathematical formulations, and practical examples to help build a comprehensive understanding of reinforcement learning algorithms.

Sources: [docs/chapter1/chapter1.md:642-658]().

---

# Page: Tabular Methods

# Tabular Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/assets/cliffwalking_1.png](docs/chapter3/assets/cliffwalking_1.png)
- [docs/chapter3/assets/cliffwalking_2.png](docs/chapter3/assets/cliffwalking_2.png)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)

</details>



Tabular Methods are a fundamental class of reinforcement learning algorithms where the value function or action-value function is represented as a lookup table. These methods are appropriate for environments with discrete and reasonably-sized state and action spaces, serving as the foundation for understanding more complex reinforcement learning algorithms.

This page covers the theory, implementation, and application of Tabular Methods in the easy-rl repository. For information about more advanced techniques, see [Deep Q-Networks](#3.2) or [Policy Gradient Methods](#3.3).

## Types of Tabular Methods

Tabular Methods in reinforcement learning can be categorized into three main families:

```mermaid
graph TD
    A["Tabular Methods"] --> B["Dynamic Programming"]
    A --> C["Monte Carlo Methods"]
    A --> D["Temporal Difference Learning"]
    
    B --> B1["Policy Evaluation"]
    B --> B2["Policy Iteration"]
    B --> B3["Value Iteration"]
    
    C --> C1["First-Visit MC"]
    C --> C2["Every-Visit MC"]
    C --> C3["Monte Carlo Control"]
    
    D --> D1["TD(0)"]
    D --> D2["TD(λ)"]
    D --> D3["SARSA"]
    D --> D4["Q-Learning"]
    
    class A,B,C,D,B1,B2,B3,C1,C2,C3,D1,D2,D3,D4 default;
```

Sources: `docs/chapter3/project1.md`

### Dynamic Programming

Dynamic Programming (DP) methods require a complete model of the environment and solve Markov Decision Processes by recursively computing value functions. They are primarily used for planning rather than learning.

### Monte Carlo Methods

Monte Carlo (MC) methods learn from complete episodes of experience. They update the value function at the end of an episode based on the actual returns obtained, without assuming knowledge of the environment dynamics.

### Temporal Difference Learning

Temporal Difference (TD) learning methods combine aspects of DP and MC. They learn from incomplete episodes by bootstrapping (updating value estimates based on other value estimates).

Key TD algorithms include:
- **TD(0)**: Updates value estimates based on the immediately next state
- **SARSA**: An on-policy TD control algorithm that updates Q-values using the action actually taken in the next state
- **Q-Learning**: An off-policy TD control algorithm that updates Q-values using the maximum value in the next state

## Q-Learning Algorithm

Q-Learning is one of the most popular tabular reinforcement learning methods. It learns the optimal action-value function directly, regardless of the policy being followed.

```mermaid
graph TD
    A["Initialize Q-table Q(s,a) arbitrarily"] --> B["Observe initial state s"]
    B --> C["For each step of episode:"]
    C --> D["Choose action a using ε-greedy policy based on Q"]
    D --> E["Take action a, observe reward r and next state s'"]
    E --> F["Update Q(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]"]
    F --> G["s ← s'"]
    G --> H{"Episode end?"}
    H -- "No" --> D
    H -- "Yes" --> I["Start new episode"]
    I --> B
    
    class A,B,C,D,E,F,G,H,I default;
```

Sources: `docs/chapter3/project1.md`

The Q-Learning update rule is:

$$Q(s, a) \leftarrow Q(s, a) + \alpha [r + \gamma \max_{a'} Q(s', a') - Q(s, a)]$$

Where:
- $Q(s, a)$ is the action-value estimate for state $s$ and action $a$
- $\alpha$ is the learning rate
- $r$ is the reward received
- $\gamma$ is the discount factor
- $\max_{a'} Q(s', a')$ is the maximum Q-value for the next state $s'$

## CliffWalking Environment

The CliffWalking-v0 environment is a classic grid-world reinforcement learning problem implemented in OpenAI Gym. It's used in the easy-rl repository to demonstrate Q-Learning.

```mermaid
graph TB
    subgraph "CliffWalking-v0 Environment (4x12 Grid)"
        Start["Start (0)"] --- 1 --- 2 --- 3 --- 4 --- 5 --- 6 --- 7 --- 8 --- 9 --- 10 --- Goal["Goal (11)"]
        12 --- 13 --- 14 --- 15 --- 16 --- 17 --- 18 --- 19 --- 20 --- 21 --- 22 --- 23
        24 --- 25 --- 26 --- 27 --- 28 --- 29 --- 30 --- 31 --- 32 --- 33 --- 34 --- 35
        36 --- C1["Cliff (37)"] --- C2["Cliff (38)"] --- C3["Cliff (39)"] --- C4["Cliff (40)"] --- C5["Cliff (41)"] --- C6["Cliff (42)"] --- C7["Cliff (43)"] --- C8["Cliff (44)"] --- C9["Cliff (45)"] --- C10["Cliff (46)"] --- 47
    end
    
    Start -- "Left" --> Start
    Start -- "Up" --> 12
    Start -- "Right" --> C1
    
    Goal -- "Right" --> Goal
    Goal -- "Up" --> 23
    
    class Start,Goal,C1,C2,C3,C4,C5,C6,C7,C8,C9,C10 default;
```

Environment characteristics:
- 4×12 grid (48 states)
- Agent starts at the bottom-left corner (position 36)
- Goal is at the bottom-right corner (position 47)
- Red region (positions 37-46) represents a cliff
- Actions: up (0), right (1), down (2), left (3)
- Reward: -1 for each step, -100 for falling into the cliff
- Episode ends when agent reaches the goal or falls into the cliff

Sources: `docs/chapter3/project1.md`

## Implementation in easy-rl

The easy-rl repository implements Q-Learning to solve the CliffWalking problem. Here's how the code entities relate to the algorithm components:

```mermaid
graph TD
    subgraph "QLearning Class Structure"
        Agent["QLearning Agent"] --> StateSpace["state_dim: Number of states (48)"]
        Agent --> ActionSpace["action_dim: Number of actions (4)"]
        Agent --> LR["learning_rate (α): Step size parameter"]
        Agent --> DiscountFactor["gamma (γ): Discount factor"]
        Agent --> QTable["Q-table: state_dim × action_dim matrix"]
        Agent --> Methods["Methods:
        - choose_action(state): Select using ε-greedy
        - update(state, action, reward, next_state, done): Update Q-values"]
    end
    
    subgraph "Training Loop"
        Init["Initialize environment and agent"] --> Episode["For each episode:"]
        Episode --> Reset["Reset environment (state = env.reset())"]
        Reset --> Step["For each step:"]
        Step --> Choose["action = agent.choose_action(state)"]
        Choose --> Interact["next_state, reward, done, _ = env.step(action)"]
        Interact --> Update["agent.update(state, action, reward, next_state, done)"]
        Update --> NextState["state = next_state"]
        NextState --> CheckDone{"done?"}
        CheckDone -- "Yes" --> TrackReward["Track rewards and moving averages"]
        CheckDone -- "No" --> Step
        TrackReward --> NextEpisode["Start next episode"]
        NextEpisode --> Reset
    end
    
    class Agent,StateSpace,ActionSpace,LR,DiscountFactor,QTable,Methods,Init,Episode,Reset,Step,Choose,Interact,Update,NextState,CheckDone,TrackReward,NextEpisode default;
```

Sources: `docs/chapter3/project1.md`

### Core Components

1. **Environment Setup**:
   ```python
   env = gym.make("CliffWalking-v0")  # 0 up, 1 right, 2 down, 3 left
   env = CliffWalkingWapper(env)
   ```

2. **Agent Initialization**:
   ```python
   agent = QLearning(
       state_dim=env.observation_space.n,
       action_dim=env.action_space.n,
       learning_rate=cfg.policy_lr,
       gamma=cfg.gamma)
   ```

3. **Training Loop**:
   ```python
   for i_ep in range(cfg.train_eps):
       ep_reward = 0
       state = env.reset()
       while True:
           action = agent.choose_action(state)
           next_state, reward, done, _ = env.step(action)
           agent.update(state, action, reward, next_state, done)
           state = next_state
           ep_reward += reward
           if done:
               break
       # Track rewards...
   ```

Sources: `docs/chapter3/project1.md`

### Key Method Implementations

The `QLearning` class implements:

1. **`choose_action(state)`**: Selects actions using an epsilon-greedy strategy:
   - With probability ε: Choose a random action (exploration)
   - With probability 1-ε: Choose the action with highest Q-value (exploitation)

2. **`update(state, action, reward, next_state, done)`**: Updates Q-values using the Q-learning formula:
   ```
   Q(state, action) ← Q(state, action) + α[reward + γ·max_a Q(next_state, a) - Q(state, action)]
   ```

Sources: `docs/chapter3/project1.md`

## Exploration vs. Exploitation

A critical aspect of reinforcement learning is balancing exploration (trying new actions to discover better strategies) and exploitation (using known good actions to maximize reward).

### ε-greedy Strategy

The ε-greedy policy is the most common approach to balance exploration and exploitation:
- With probability ε: Select a random action (exploration)
- With probability 1-ε: Select the action with the highest Q-value (exploitation)

During training, epsilon is typically annealed (gradually decreased) over time to shift from exploration to exploitation as the agent gains more knowledge about the environment.

Sources: `docs/chapter3/project1.md:69-70`

## Performance Tracking

To monitor training progress, the repository tracks:

1. **Episode Rewards**: The total reward collected in each episode
2. **Moving Average Rewards**: A smoothed version of the rewards to better visualize trends

```python
rewards.append(ep_reward)
if ma_rewards:
    ma_rewards.append(ma_rewards[-1]*0.9+ep_reward*0.1)
else:
    ma_rewards.append(ep_reward)
```

The optimal performance in the CliffWalking environment is around -13 reward per episode, representing the shortest path from start to goal (13 steps with -1 reward each).

Sources: `docs/chapter3/project1.md:51-55`

## Comparison of Tabular Methods

| Method | Type | Policy Dependence | Bootstrapping | Episode Requirement | Model Requirement |
|--------|------|-------------------|---------------|---------------------|-------------------|
| **Dynamic Programming** | Planning | On-policy | Yes | No (iterative) | Full model required |
| **Monte Carlo** | Learning | On/Off-policy | No | Complete episodes | No model required |
| **SARSA** | Learning | On-policy | Yes | Can learn from incomplete episodes | No model required |
| **Q-Learning** | Learning | Off-policy | Yes | Can learn from incomplete episodes | No model required |

Sources: `docs/chapter3/project1.md`

## Applications and Limitations

### Applications
- Small, discrete state and action spaces
- Environments where exact representations of value functions are needed
- Toy problems and educational demonstrations like CliffWalking
- Baseline algorithms for comparing more complex methods

### Limitations
- **Curse of Dimensionality**: Tables grow exponentially with state/action dimensions
- No generalization between similar states
- Impractical for continuous state spaces or large discrete spaces
- Memory inefficient for complex environments

For environments with large or continuous state spaces, function approximation methods like [Deep Q-Networks](#3.2) are more appropriate.

Sources: `docs/chapter3/project1.md`, `docs/chapter7/project2.md`, `docs/chapter12/project3.md`

## Project Requirements

The CliffWalking Q-learning project in easy-rl requires students to:

1. Implement Q-learning algorithm
2. Train the agent on the CliffWalking-v0 environment
3. Plot learning curves:
   - Raw rewards vs. episodes
   - Moving average rewards vs. episodes
4. Document hyperparameters and results

Key hyperparameters to consider include:
- Learning rate (α)
- Discount factor (γ)
- Exploration rate (ε) and its decay strategy

Sources: `docs/chapter3/project1.md:59-65`

---

# Page: Deep Q-Networks

# Deep Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/ch6/6.1.png](docs/img/ch6/6.1.png)
- [docs/img/ch6/6.10.png](docs/img/ch6/6.10.png)
- [docs/img/ch6/6.7.png](docs/img/ch6/6.7.png)
- [notebooks/A2C.ipynb](notebooks/A2C.ipynb)
- [notebooks/DDPG.ipynb](notebooks/DDPG.ipynb)
- [notebooks/DQN.ipynb](notebooks/DQN.ipynb)
- [notebooks/DoubleDQN.ipynb](notebooks/DoubleDQN.ipynb)
- [notebooks/DuelingDQN.ipynb](notebooks/DuelingDQN.ipynb)
- [notebooks/MonteCarlo.ipynb](notebooks/MonteCarlo.ipynb)
- [notebooks/NoisyDQN.ipynb](notebooks/NoisyDQN.ipynb)
- [notebooks/PER_DQN.ipynb](notebooks/PER_DQN.ipynb)
- [notebooks/PPO.ipynb](notebooks/PPO.ipynb)
- [notebooks/PolicyGradient.ipynb](notebooks/PolicyGradient.ipynb)
- [notebooks/common/multiprocessing_env.py](notebooks/common/multiprocessing_env.py)

</details>



Deep Q-Networks (DQN) is a foundational reinforcement learning algorithm that combines Q-learning with deep neural networks. This page covers the implementation of DQN and its variants in the EasyRL repository, focusing on how these algorithms approximate the Q-function using neural networks rather than traditional Q-tables, allowing them to scale to problems with large state spaces.

For simpler tabular methods like Q-learning and SARSA, see [Tabular Methods](#3.1).

## Introduction to DQN

DQN was introduced by DeepMind in 2013 and popularized through their Nature paper in 2015. The algorithm addresses two major limitations of traditional Q-learning:

1. **Handling large state spaces**: By using neural networks instead of tables to approximate the Q-function
2. **Improving learning stability**: Through techniques like experience replay and target networks

The core innovations in DQN include:

- **Neural network approximation**: Using a neural network to estimate Q-values
- **Experience replay buffer**: Storing and randomly sampling transitions to break correlations between consecutive samples
- **Target network**: Using a separate network that is periodically updated to provide stable Q-value targets

```mermaid
flowchart TD
    subgraph "DQN Core Components"
        A["Policy Network"] --> B["Action Selection"]
        C["Experience Replay Buffer"] --> D["Random Sampling"]
        E["Target Network"] --> F["Stable Q-targets"]
        D --> G["Network Update"]
        F --> G
        G --> A
        G -.-> E
    end
```

Sources: [notebooks/DQN.ipynb:25-45](),(notebooks/DQN.ipynb:52-85](),[notebooks/DQN.ipynb:98-187]()

## DQN Architecture

### Neural Network Model

DQN uses a multi-layer perceptron (MLP) to approximate the Q-function. In the EasyRL implementation, this network consists of:

- Input layer: Takes the state as input (size equals the state dimension)
- Hidden layer: Typically 128 neurons with ReLU activation
- Output layer: Produces Q-values for each action (size equals the action dimension)

```mermaid
graph TD
    subgraph "MLP Network Architecture"
        I["Input Layer (n_states)"] --> H["Hidden Layer (128)"]
        H --> O["Output Layer (n_actions)"]
        
        I1["FC1 (Linear Transform)"] --> I2["ReLU Activation"]
        H1["FC2 (Linear Transform)"] --> H2["ReLU Activation"]
        O1["FC3 (Linear Transform)"] --> O2["Q-values"]
    end
```

Sources: [notebooks/DQN.ipynb:25-45]()

### Experience Replay

The experience replay buffer stores transitions (state, action, reward, next_state, done) and allows the agent to learn from past experiences multiple times. This breaks the correlation between consecutive samples and improves learning efficiency.

```mermaid
flowchart LR
    subgraph "Experience Replay Buffer"
        A["New Experience"] --> B["Buffer with Capacity N"]
        B --> C["Random Batch Sampling"]
        C --> D["Network Update"]
        D --> E["Agent Improvement"]
    end
```

Sources: [notebooks/DQN.ipynb:52-85]()

### DQN Algorithm Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant ReplayBuffer
    participant PolicyNet
    participant TargetNet

    Agent->>Environment: Select action (ε-greedy)
    Environment->>Agent: Return next_state, reward, done
    Agent->>ReplayBuffer: Store (state, action, reward, next_state, done)
    
    loop Every step
        ReplayBuffer->>PolicyNet: Sample batch
        PolicyNet->>PolicyNet: Compute Q(s,a)
        TargetNet->>TargetNet: Compute Q_target(s',a')
        PolicyNet->>PolicyNet: Compute loss
        PolicyNet->>PolicyNet: Update weights
    end
    
    loop Every C steps
        PolicyNet->>TargetNet: Copy weights
    end
```

Sources: [notebooks/DQN.ipynb:98-187]()

## DQN Implementation

The core DQN class contains the following key components:

1. **Policy network and target network**: Two identical network structures, where the target network is periodically updated with the weights from the policy network
2. **Action selection method**: Uses ε-greedy exploration strategy
3. **Update method**: Calculates the loss between current Q-values and target Q-values

### DQN Class Structure

```mermaid
classDiagram
    class DQN {
        +policy_net
        +target_net
        +memory
        +optimizer
        +epsilon
        +gamma
        +sample_action()
        +update()
        +predict_action()
    }

    class MLP {
        +fc1
        +fc2
        +fc3
        +forward()
    }

    class ReplayBuffer {
        +capacity
        +buffer
        +push()
        +sample()
    }

    DQN --> MLP: uses
    DQN --> ReplayBuffer: uses
```

Sources: [notebooks/DQN.ipynb:98-187]()

### Key Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `gamma` | Discount factor | 0.99 |
| `epsilon_start` | Initial exploration rate | 0.95 |
| `epsilon_end` | Final exploration rate | 0.01 |
| `epsilon_decay` | Rate of exploration decay | 500 |
| `batch_size` | Number of samples per update | 64 |
| `buffer_size` | Capacity of replay buffer | 10000 |
| `target_update` | Update frequency of target network | 4 |
| `hidden_dim` | Size of hidden layer | 256 |

Sources: [notebooks/DQN.ipynb:305-324]()

## DQN Variants

The EasyRL repository implements several DQN variants, each addressing specific limitations of the original algorithm.

### Double DQN

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection and evaluation:

- The policy network selects the action
- The target network evaluates the action

The key difference is in how the target Q-value is calculated:

```
# Standard DQN
next_value = target_net(next_state).max(1)[0]

# Double DQN
next_actions = policy_net(next_state).argmax(1)
next_value = target_net(next_state).gather(1, next_actions.unsqueeze(1))
```

Sources: [notebooks/DoubleDQN.ipynb:172-176]()

### Dueling DQN

Dueling DQN modifies the network architecture to separately estimate the state value function V(s) and the advantage function A(s,a), then combines them to get the Q-value.

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        I["Input (State)"] --> F["Feature Layer"]
        F --> V["Value Stream"]
        F --> A["Advantage Stream"]
        V --> Q["Q-value Calculation"]
        A --> Q
    end
```

This separation helps identify valuable states without having to learn the effect of each action in that state.

Sources: [notebooks/DuelingDQN.ipynb:7-19]()

### Prioritized Experience Replay (PER) DQN

PER-DQN modifies the experience replay buffer to prioritize transitions with higher TD errors (indicating more potential for learning).

```mermaid
flowchart LR
    subgraph "Prioritized Experience Replay"
        A["Experience"] --> B["TD Error Calculation"]
        B --> C["Priority Assignment"]
        C --> D["Proportional Sampling"]
        D --> E["Importance Sampling Correction"]
        E --> F["Network Update"]
    end
```

This focuses learning on transitions where the model's predictions are furthest from the target, potentially speeding up learning.

Sources: [notebooks/PER_DQN.ipynb:7-11]()

### Noisy DQN

Noisy DQN replaces the epsilon-greedy exploration strategy with parametric noise added to the network weights.

```mermaid
flowchart TD
    subgraph "Noisy DQN Exploration"
        A["Standard Linear Layer"] --> B["Noisy Linear Layer"]
        B --> C["Weight = μ + σ⊙ε"]
        C --> D["Parameter Noise-based Exploration"]
        D --> E["No ε-greedy Needed"]
    end
```

This approach allows for state-dependent exploration, potentially leading to more efficient exploration strategies.

Sources: [notebooks/NoisyDQN.ipynb:7-11]()

## Experimental Results

DQN and its variants have been tested on classic environments like CartPole-v1, where they typically achieve the maximum reward (200) after sufficient training episodes.

| Algorithm | Avg. Episodes to Solve | Final Performance |
|-----------|------------------------|-------------------|
| DQN       | ~100                   | 200               |
| Double DQN| ~90                    | 200               |
| Dueling DQN| ~80                   | 200               |
| PER DQN   | ~70                    | 200               |
| Noisy DQN | ~85                    | 200               |

The training progression typically shows:
1. Initial exploration phase with low rewards
2. Rapid improvement as the agent learns
3. Stabilization at or near maximum reward

Sources: [notebooks/DQN.ipynb:376-444](), [notebooks/DoubleDQN.ipynb:376-444]()

## Example Usage

To train a DQN agent on the CartPole-v1 environment:

1. Create a configuration object with hyperparameters
2. Initialize the environment and agent
3. Train the agent
4. Test the trained agent

The training process includes:
- Episode-by-episode progress tracking
- Reward logging
- Visualization of learning curves

Sources: [notebooks/DQN.ipynb:365-375](), [notebooks/DQN.ipynb:429-449]()

## Conclusion

DQN and its variants represent a significant advancement in reinforcement learning, enabling the application of Q-learning to problems with large state spaces. The EasyRL implementation provides clear, modular code for these algorithms, making them accessible for learning and experimentation.

The various DQN improvements (Double, Dueling, PER, Noisy) address specific limitations of the original algorithm, and users can choose the variant that best fits their application requirements.

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md](papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md)
- [papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md](papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md)
- [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md](papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md)
- [papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md](papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md)
- [papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md](papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md)
- [papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md](papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md)
- [papers/Policy_gradient/Proximal Policy Optimization Algorithms.md](papers/Policy_gradient/Proximal Policy Optimization Algorithms.md)
- [papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md](papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md)
- [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md](papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md)
- [papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md](papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md)
- [papers/Policy_gradient/Trust Region Policy Optimization.md](papers/Policy_gradient/Trust Region Policy Optimization.md)

</details>



## Purpose and Scope

This document explains Policy Gradient Methods, a family of reinforcement learning algorithms that directly optimize the policy function to maximize expected returns. Unlike value-based methods such as DQN which first learn a value function and then derive a policy, policy gradient methods directly parameterize and optimize the policy.

Policy gradient methods are particularly well-suited for:
- Continuous action spaces
- Learning stochastic policies (beneficial for exploration)
- Problems where the optimal policy is easier to represent than the optimal value function

This page covers the mathematical foundations, key algorithms, implementation considerations, and advanced techniques used in modern policy gradient approaches.

For information about value-based methods, see [Deep Q-Networks](#3.2).
For information about actor-critic methods that combine policy-based and value-based approaches, see [Actor-Critic Methods](#3.4).

## Theoretical Foundations

### Policy Gradient Theorem

Policy gradient methods optimize a parameterized policy πθ(a|s) by updating parameters θ in the direction of higher expected returns. The policy gradient theorem provides the mathematical foundation:

```
∇θJ(θ) = E[∇θ log πθ(a|s) · Qπ(s,a)]
```

Where:
- J(θ) is the expected return
- ∇θ is the gradient with respect to policy parameters
- Qπ(s,a) is the action-value function under policy π

### Advantage Function

In practice, we often use the advantage function A(s,a) instead of Q(s,a) to reduce variance:

```
A(s,a) = Q(s,a) - V(s)
```

The policy gradient then becomes:

```
∇θJ(θ) = E[∇θ log πθ(a|s) · A(s,a)]
```

Sources: papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md

## Policy Gradient Algorithms

### Policy Gradient Landscape

```mermaid
graph TD
    PG["Policy Gradient Methods"]
    VPOL["Stochastic Policy Methods"] --> REINFORCE["REINFORCE (Vanilla PG)"]
    VPOL --> AC["Actor-Critic Methods"]
    VPOL --> TR["Trust Region Methods"]
    DPOL["Deterministic Policy Methods"] --> DPG["Deterministic Policy Gradient"]
    DPOL --> DDPG["Deep Deterministic Policy Gradient"]
    AC --> A3C["Asynchronous Advantage Actor-Critic (A3C)"]
    TR --> TRPO["Trust Region Policy Optimization (TRPO)"]
    TR --> PPO["Proximal Policy Optimization (PPO)"]
    DPG --> DDPG
    DDPG --> TD3["Twin Delayed DDPG (TD3)"]
    AC --> SAC["Soft Actor-Critic (SAC)"]
    PG --> VPOL
    PG --> DPOL

    classDef default font-size:12px;
```

Sources: papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md, papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md

### Vanilla Policy Gradient (REINFORCE)

The simplest policy gradient algorithm is REINFORCE, which uses Monte Carlo returns to estimate Qπ(s,a):

```
∇θJ(θ) ≈ ∇θ log πθ(at|st) · Gt
```

Where Gt = ∑ γt'−t rt' is the discounted return from time t onwards.

REINFORCE works but suffers from high variance, leading to the development of more advanced methods.

### Trust Region Policy Optimization (TRPO)

TRPO improves stability by constraining policy updates to ensure the new policy doesn't deviate too much from the old one:

```
maximize_θ E[πθ(a|s)/πθ_old(a|s) · A(s,a)]
subject to KL(πθ_old, πθ) ≤ δ
```

Where KL is the Kullback-Leibler divergence between policies.

TRPO guarantees monotonic policy improvement but is computationally complex.

Sources: papers/Policy_gradient/Trust Region Policy Optimization.md

### Proximal Policy Optimization (PPO)

PPO simplifies TRPO while maintaining its benefits by using a clipped objective function:

```
L^CLIP(θ) = E[min(rt(θ) · At, clip(rt(θ), 1-ε, 1+ε) · At)]
```

Where:
- rt(θ) = πθ(at|st)/πθ_old(at|st) is the probability ratio
- At is the advantage estimate
- ε is the clipping parameter (typically 0.2)

PPO is simpler to implement and tune than TRPO but provides similar performance improvements.

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md

### Actor-Critic Implementation

```mermaid
graph TD
    State["State Input"] --> PolicyNetwork["Policy Network (Actor)"]
    State --> ValueNetwork["Value Network (Critic)"]
    PolicyNetwork --> ActionDistribution["Action Distribution"]
    ActionDistribution --> Action["Action Output"]
    ValueNetwork --> ValueEstimate["Value Estimate"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    Reward --> AdvantageCalculation["Advantage Calculation"]
    NextState --> AdvantageCalculation
    ValueEstimate --> AdvantageCalculation
    AdvantageCalculation --> PolicyLoss["Policy Loss Calculation"]
    Reward --> ValueLoss["Value Loss Calculation"]
    NextState --> ValueLoss
    ValueEstimate --> ValueLoss
    PolicyLoss --> PolicyOptimizer["Policy Optimizer"]
    ValueLoss --> ValueOptimizer["Value Optimizer"]
    PolicyOptimizer --> PolicyNetwork
    ValueOptimizer --> ValueNetwork
```

Sources: papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md

### Deterministic Policy Gradient (DPG)

DPG extends policy gradient methods to deterministic policies, where the policy directly outputs an action rather than a distribution:

```
∇θJ(θ) = E[∇θ μθ(s) · ∇a Q^μ(s,a)|a=μθ(s)]
```

Where μθ(s) is a deterministic policy.

This approach reduces the need for sampling in the action space, leading to more sample-efficient learning in continuous action domains.

Sources: papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md

### Asynchronous Advantage Actor-Critic (A3C)

A3C uses multiple parallel agents to collect experience and update a shared policy network:

```mermaid
graph TD
    GlobalNetwork["Global Policy and Value Networks"] --> Worker1["Worker 1"]
    GlobalNetwork --> Worker2["Worker 2"]
    GlobalNetwork --> Worker3["Worker 3"]
    GlobalNetwork --> WorkerN["Worker N"]
    
    subgraph Worker["Worker Process"]
        LocalNetwork["Local Copy of Networks"] --> Interact["Interact with Environment"]
        Interact --> CollectExperience["Collect Experience"]
        CollectExperience --> CalculateAdvantage["Calculate Advantage"]
        CalculateAdvantage --> ComputeGradients["Compute Gradients"]
        ComputeGradients --> ApplyGradients["Apply Gradients to Global Networks"]
        ApplyGradients --> SyncNetworks["Sync Local Networks with Global"]
    end
    
    Worker1 --> GlobalNetwork
    Worker2 --> GlobalNetwork
    Worker3 --> GlobalNetwork
    WorkerN --> GlobalNetwork
```

A3C eliminates the need for experience replay by using asynchronous updates from multiple workers, improving stability and training speed.

Sources: papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md

## Advanced Techniques

### Generalized Advantage Estimation (GAE)

GAE provides a framework for estimating the advantage function that allows for a trade-off between bias and variance:

```
A^GAE(γ,λ) = ∑ (γλ)^l δ^V_t+l
```

Where:
- δ^V_t = rt + γV(st+1) - V(st) is the TD error
- γ is the discount factor
- λ controls the bias-variance tradeoff (λ=0 for high bias, λ=1 for high variance)

GAE is commonly used in algorithms like PPO and TRPO to improve sample efficiency and stability.

Sources: papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md

### Off-policy Methods

#### Soft Actor-Critic (SAC)

SAC combines off-policy learning with entropy maximization to improve exploration:

```
J(π) = E[∑ r(st,at) + α·H(π(·|st))]
```

Where:
- H is the entropy of the policy
- α is a temperature parameter that controls the exploration-exploitation trade-off

SAC automatically adjusts the temperature parameter to maintain a target entropy level, making it highly sample efficient.

Sources: papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md

#### Twin Delayed DDPG (TD3)

TD3 addresses function approximation errors in DDPG through three key techniques:

1. **Clipped Double Q-learning**: Uses two Q-networks and takes the minimum to reduce overestimation bias
2. **Delayed Policy Updates**: Updates the policy less frequently than the Q-functions
3. **Target Policy Smoothing**: Adds noise to the target action to make it harder for the policy to exploit Q-function errors

```
y = r + γ·min(Q_1(s', π(s') + ε), Q_2(s', π(s') + ε))
```

Where ε is noise clipped to a specific range.

Sources: papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

## Implementation Considerations

### Policy Network Architecture

Policy networks typically output:
- For discrete actions: logits for a categorical distribution
- For continuous actions: mean and (optionally) standard deviation for a Gaussian distribution

For continuous actions, the output is often scaled to match the action range, and the standard deviation can be state-dependent or a separate learnable parameter.

### Value and Advantage Estimation

Several methods exist for advantage estimation:

1. **Monte Carlo**: A(s,a) ≈ G - V(s)
2. **One-step TD**: A(s,a) ≈ r + γV(s') - V(s)
3. **GAE**: A blend of MC and TD methods controlled by λ

### Exploration vs. Exploitation

Policy gradient methods handle exploration through:
- **Stochastic policies**: Inherent randomness in action selection
- **Entropy regularization**: Adding an entropy bonus to the objective
- **Parameter space noise**: Adding noise to policy parameters

### Key Hyperparameters

| Hyperparameter | Typical Values | Effect |
|----------------|----------------|--------|
| Learning rate | 1e-4 to 3e-4 | Controls step size for optimization |
| Discount factor (γ) | 0.99 | Controls focus on short vs. long-term rewards |
| GAE parameter (λ) | 0.95 | Controls bias-variance tradeoff in advantage estimation |
| PPO clip range (ε) | 0.2 | Limits policy change per update |
| Entropy coefficient | 0.01 | Controls exploration through policy entropy |

### Code Structure

```mermaid
graph LR
    PolicyNetwork["Policy Network"] --> ActionSelection["Action Selection"]
    ValueNetwork["Value Network"] --> AdvantageEstimation["Advantage Estimation"]
    PolicyNetwork --> PolicyLoss["Policy Loss"]
    ValueNetwork --> ValueLoss["Value Loss"]
    AdvantageEstimation --> PolicyLoss
    Experience["Experience Collection"] --> BatchProcessing["Batch Processing"]
    BatchProcessing --> AdvantageEstimation
    BatchProcessing --> PolicyLoss
    BatchProcessing --> ValueLoss
    PolicyLoss --> Optimization["Optimization"]
    ValueLoss --> Optimization
    Optimization --> PolicyNetwork
    Optimization --> ValueNetwork
```

### Continuous vs. Discrete Actions

| Action Type | Policy Output | Suitable Algorithms |
|-------------|---------------|---------------------|
| Discrete | Categorical distribution (softmax) | A3C, PPO, TRPO |
| Continuous | Gaussian distribution (mean, std) | PPO, TRPO, SAC |
| Continuous (deterministic) | Direct action values | DDPG, TD3 |

## Conclusion

Policy gradient methods are powerful tools for reinforcement learning, especially in continuous control problems. By directly optimizing the policy, these methods can learn effective behaviors in complex environments. The field continues to advance with innovations in advantage estimation, trust region optimization, and off-policy learning.

The choice of algorithm depends on the problem characteristics, computational resources, and sample efficiency requirements. Modern approaches like PPO, SAC, and TD3 have shown strong performance across a wide range of tasks while being relatively simple to implement and tune.

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter9/chapter9.md](docs/chapter9/chapter9.md)
- [papers/Policy_gradient/PDF/A Distributional Perspective on Reinforcement Learning.pdf](papers/Policy_gradient/PDF/A Distributional Perspective on Reinforcement Learning.pdf)
- [papers/Policy_gradient/PDF/High-Dimensional Continuous Control Using Generalised Advantage Estimation.pdf](papers/Policy_gradient/PDF/High-Dimensional Continuous Control Using Generalised Advantage Estimation.pdf)
- [papers/Policy_gradient/PDF/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.pdf](papers/Policy_gradient/PDF/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.pdf)

</details>



This document explains Actor-Critic methods, a family of reinforcement learning algorithms that combine policy-based and value-based approaches. Actor-Critic methods address the high variance issue in policy gradient methods by incorporating a value function approximator to stabilize learning. For information on pure policy gradient methods, see [Policy Gradient Methods](#3.3), and for value-based methods, see [Deep Q-Networks](#3.2).

## 1. Introduction to Actor-Critic Methods

Actor-Critic methods combine the strengths of policy gradient methods with temporal difference learning. They employ two main components:

1. **Actor**: The policy function π_θ(a|s) that learns to select actions
2. **Critic**: The value function V_π(s) that evaluates the actor's policy

Unlike REINFORCE, which requires complete episode trajectories before updating parameters, Actor-Critic methods can perform updates at each time step by using the critic's value estimation to approximate expected returns.

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        A["Environment"] -->|"State s"| B["Actor (Policy π_θ)"]
        B -->|"Action a"| A
        A -->|"State s, Reward r"| C["Critic (Value Function V_π)"]
        C -->|"Value Estimate"| D["Advantage Calculation"]
        D -->|"Policy Gradient Update"| B
    end
```

Sources: docs/chapter9/chapter9.md:1-4

## 2. Policy Gradient and Value Function Review

### 2.1 Policy Gradient Recap

In policy gradient methods like REINFORCE, the parameter update for policy θ is:

$$\nabla \bar{R}_{\theta} \approx \frac{1}{N} \sum_{n=1}^{N} \sum_{t=1}^{T_{n}}\left(\sum_{t^{\prime}=t}^{T_{n}} \gamma^{t^{\prime}-t} r_{t^{\prime}}^{n}-b\right) \nabla \log p_{\theta}\left(a_{t}^{n} \mid s_{t}^{n}\right)$$

This equation computes the gradient by:
1. Calculating the cumulative reward from time t to the end of episode
2. Subtracting a baseline value b to reduce variance
3. Multiplying by the gradient of the log probability of taking action a_t in state s_t

The key challenge with this approach is the high variance of the cumulative reward G, as it samples from a random distribution.

Sources: docs/chapter9/chapter9.md:6-15

### 2.2 Value Function Recap

Value-based methods estimate the expected returns using value functions:
- State value function V_π(s): Expected return when starting in state s and following policy π
- Action value function Q_π(s,a): Expected return when taking action a in state s and then following policy π

```mermaid
graph LR
    subgraph "Value Functions"
        A["State s"] -->|"V_π(s)"| B["Expected Return\nfollowing policy π"]
        C["State-Action Pair\n(s,a)"] -->|"Q_π(s,a)"| D["Expected Return\ntaking action a then\nfollowing policy π"]
    end
```

Sources: docs/chapter9/chapter9.md:24-38

## 3. Advantage Actor-Critic Algorithm (A2C)

### 3.1 Advantage Function

The A2C algorithm uses an advantage function to determine how much better an action is compared to the average action in a given state:

$$A^{\theta}(s, a) = Q_{\pi_\theta}(s, a) - V_{\pi_\theta}(s)$$

This advantage function replaces the term $\sum_{t^{\prime}=t}^{T_{n}} \gamma^{t^{\prime}-t} r_{t^{\prime}}^{n}-b$ in the policy gradient equation, providing a more stable gradient estimate.

```mermaid
graph TD
    subgraph "Advantage Calculation"
        A["Q_π(s,a)"] --> C["A_π(s,a) = Q_π(s,a) - V_π(s)"]
        B["V_π(s)"] --> C
        C -->|"If A_π(s,a) > 0"| D["Action is better than average"]
        C -->|"If A_π(s,a) < 0"| E["Action is worse than average"]
    end
```

Sources: docs/chapter9/chapter9.md:42-49

### 3.2 One-Step TD Estimate

To simplify computation, A2C approximates the Q-value using one-step temporal difference (TD) learning:

$$Q_{\pi}(s_t, a_t) \approx r_t + V_{\pi}(s_{t+1})$$

This allows the advantage function to be rewritten as:

$$A^{\theta}(s_t, a_t) \approx r_t + V_{\pi}(s_{t+1}) - V_{\pi}(s_t)$$

This form is known as the TD error and represents a one-step advantage estimate.

Sources: docs/chapter9/chapter9.md:58-73

### 3.3 A2C Algorithm Flow

The A2C algorithm follows these steps:

```mermaid
flowchart TD
    A["Initialize Actor π_θ and Critic V_π"] --> B["Collect experience by\ninteracting with environment"]
    B --> C["Estimate value function V_π\nusing collected data"]
    C --> D["Update policy π_θ using\nadvantage estimates"]
    D --> E["New policy π'_θ"]
    E --> B
```

Sources: docs/chapter9/chapter9.md:79-83

### 3.4 Network Architecture

In practice, the actor and critic networks often share early layers to improve learning efficiency, especially when processing complex inputs like images.

```mermaid
graph TD
    subgraph "Actor-Critic Network Architecture"
        A["Input State s"] --> B["Shared Feature Extraction Layers\n(e.g., CNN for images)"]
        B --> C["Actor Network Layers"]
        B --> D["Critic Network Layers"]
        C --> E["Action Distribution\nπ_θ(a|s)"]
        D --> F["State Value\nV_π(s)"]
    end
```

Sources: docs/chapter9/chapter9.md:92-103

## 4. Asynchronous Advantage Actor-Critic (A3C)

### 4.1 Parallel Training

A3C extends A2C by using multiple parallel worker agents to collect experience simultaneously. This approach:
1. Speeds up training
2. Improves exploration through environment diversity
3. Decorrelates experiences, leading to more stable learning

```mermaid
graph TD
    subgraph "A3C Architecture"
        A["Global Network\n(Actor & Critic)"] --> B["Worker 1"]
        A --> C["Worker 2"]
        A --> D["Worker N"]
        B -->|"Copy Parameters"| E["Worker 1 Actor-Critic"]
        C -->|"Copy Parameters"| F["Worker 2 Actor-Critic"]
        D -->|"Copy Parameters"| G["Worker N Actor-Critic"]
        E -->|"Interact with\nEnvironment 1"| H["Environment 1"]
        F -->|"Interact with\nEnvironment 2"| I["Environment 2"]
        G -->|"Interact with\nEnvironment N"| J["Environment N"]
        E -->|"Compute Gradients"| K["Gradient 1"]
        F -->|"Compute Gradients"| L["Gradient 2"]
        G -->|"Compute Gradients"| M["Gradient N"]
        K --> N["Update Global Network"]
        L --> N
        M --> N
    end
```

Sources: docs/chapter9/chapter9.md:106-127

### 4.2 A3C Workflow

The A3C algorithm operates as follows:
1. Initialize a global network with actor and critic parameters
2. Launch multiple worker processes
3. Each worker:
   - Copies the global network parameters
   - Interacts with its own instance of the environment
   - Computes gradients based on collected experience
   - Sends gradients back to update the global network
4. Workers operate asynchronously without waiting for each other

Sources: docs/chapter9/chapter9.md:118-127

## 5. Pathwise Derivative Policy Gradient

### 5.1 Concept

Pathwise derivative policy gradient is a variant of Actor-Critic that can be viewed in two ways:
1. As a modification of DQN for continuous action spaces
2. As a special Actor-Critic where the critic directly advises the actor on which actions to take

In this approach, the critic (Q-function) not only evaluates actions but also helps the actor select better actions.

```mermaid
graph LR
    subgraph "Traditional Actor-Critic"
        AC1["Critic"] -->|"Good/Bad\nEvaluation"| AA1["Actor"]
    end
    subgraph "Pathwise Derivative Approach"
        AC2["Critic"] -->|"Suggests Better\nActions"| AA2["Actor"]
    end
```

Sources: docs/chapter9/chapter9.md:130-136

### 5.2 Q-Function Optimization

The pathwise derivative approach trains the actor to maximize the Q-function output:

$$\pi'(s) = \arg\max_a Q_{\pi}(s, a)$$

This is implemented by:
1. Freezing the critic (Q-network) parameters
2. Updating the actor to output actions that maximize the Q-value
3. Using gradient ascent to improve the actor's policy

```mermaid
graph TD
    subgraph "Pathwise Derivative Training"
        A["State s"] --> B["Actor π_θ"]
        B -->|"Action a"| C["Critic Q_π(s,a)"]
        C -->|"Q-value"| D["Loss = -Q_π(s,a)"]
        D -->|"Backpropagate\nto Actor"| B
        A -->|"Also input to"| C
    end
```

Sources: docs/chapter9/chapter9.md:136-152

### 5.3 Algorithm Modifications from DQN

The pathwise derivative approach modifies the DQN algorithm in four key ways:

1. Uses an actor network to select actions instead of argmax over Q-values
2. Replaces argmax operations with actor policy evaluations
3. Adds actor network training to maximize Q-values
4. Includes target networks for both actor and critic for stability

```mermaid
flowchart TD
    A["Initialize actor π and critic Q networks"] --> B["Initialize target networks π̂ and Q̂"]
    B --> C["Collect experience using actor π"]
    C --> D["Sample batch from replay buffer"]
    D --> E["Compute target y = r + γQ̂(s', π̂(s'))"]
    E --> F["Update critic Q to minimize (Q(s,a) - y)²"]
    F --> G["Update actor π to maximize Q(s,π(s))"]
    G --> H["Soft update target networks π̂ and Q̂"]
    H --> C
```

Sources: docs/chapter9/chapter9.md:168-187

## 6. Connection to Generative Adversarial Networks

Actor-Critic methods share structural similarities with Generative Adversarial Networks (GANs):

| GAN Component | Actor-Critic Counterpart |
|---------------|--------------------------|
| Generator     | Actor (Policy) |
| Discriminator | Critic (Value Function) |
| Generate realistic samples | Generate high-value actions |
| Evaluate sample authenticity | Evaluate action quality |

These similarities allow techniques from GAN research to potentially improve Actor-Critic methods and vice versa.

Sources: docs/chapter9/chapter9.md:190-195, docs/chapter9/chapter9.md:196-204

## Summary

Actor-Critic methods represent a powerful hybrid approach in reinforcement learning that combines the strengths of policy-based and value-based methods. These algorithms:

1. Use a critic to evaluate the actor's policy and reduce variance in updates
2. Enable single-step updates without requiring complete episode trajectories
3. Can be parallelized (A3C) for faster and more stable training
4. Can be adapted for continuous action spaces using pathwise derivatives
5. Share structural similarities with GANs, potentially enabling cross-application of optimization techniques

These methods form a critical foundation for many advanced reinforcement learning algorithms in both discrete and continuous action domains.

---

# Page: Continuous Action Spaces

# Continuous Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter12/chapter12.md](docs/chapter12/chapter12.md)
- [docs/chapter8/chapter8.md](docs/chapter8/chapter8.md)
- [docs/img/ch8/8.2.png](docs/img/ch8/8.2.png)
- [docs/img/ch8/8.3.png](docs/img/ch8/8.3.png)

</details>



## Purpose and Scope

This document explains how reinforcement learning algorithms handle continuous action spaces, which present unique challenges compared to discrete action spaces. We focus on the techniques and algorithms that enable agents to output real-valued actions, which is essential for tasks like robotic control, autonomous driving, and other physical control problems. For information about discrete action methods, see [Tabular Methods](#3.1) and [Deep Q-Networks](#3.2).

## Discrete vs Continuous Action Spaces

In reinforcement learning, action spaces define the set of possible actions an agent can take in an environment. These action spaces can be classified into two main categories:

```mermaid
graph LR
    A["Discrete Action Space"] --> B["Finite set of distinct actions<br/>Examples: Up/Down/Left/Right,<br/>Game controller buttons"]
    C["Continuous Action Space"] --> D["Infinite set of real-valued actions<br/>Examples: Steering angle [-1.0, 1.0],<br/>Joint torques, Motor voltages"]
```

**Discrete action spaces** contain a finite number of distinct actions. For example:
- In CartPole: pushing the cart left or right
- In Frozen Lake: moving the turtle up, down, left, or right
- In Atari Pong: 6 possible button actions

**Continuous action spaces** involve actions that are real-valued and often represented as vectors. For example:
- The magnitude of force to apply to a cart
- The exact angle to turn a steering wheel
- The voltage applied to each rotor in a quadcopter
- The angles for each of the 50+ joints in a complex robot

Sources: [docs/chapter12/chapter12.md:3-11](docs/chapter12/chapter12.md:3-11)

## Challenges with Continuous Action Spaces

The primary challenge with continuous action spaces is that traditional value-based methods like Q-learning and DQN rely on finding the action that maximizes the Q-value:

```
a = argmax_a Q(s, a)
```

This maximization is trivial for discrete actions where we can simply evaluate each possible action. However, with continuous action spaces, we cannot enumerate all possible actions since there are infinitely many.

Sources: [docs/chapter8/chapter8.md:7-13](docs/chapter8/chapter8.md:7-13)

## Approaches for Handling Continuous Action Spaces

```mermaid
graph TD
    A["Continuous Action Space Challenge:<br/>Find argmax_a Q(s,a)"] --> B["Approach 1: Action Sampling<br/>Sample N actions and pick best"]
    A --> C["Approach 2: Gradient Ascent<br/>Optimize action using gradient methods"]
    A --> D["Approach 3: Special Network Architecture<br/>Design Q-function for analytical solution"]
    A --> E["Approach 4: Actor-Critic Methods<br/>Use policy network to directly output actions"]
```

### 1. Action Sampling

The simplest approach is to sample N possible actions, evaluate them using the Q-function, and select the one with the highest Q-value. This approach is computationally efficient when using GPUs to evaluate multiple actions in parallel, but it may not find the truly optimal action.

Sources: [docs/chapter8/chapter8.md:16-17](docs/chapter8/chapter8.md:16-17)

### 2. Gradient Ascent

Since finding the optimal action is an optimization problem, we can use gradient ascent to iteratively adjust the action to maximize the Q-value. The disadvantages include:
- Risk of finding local optima instead of global optima
- Computationally expensive, requiring multiple iterations to find the optimal action

Sources: [docs/chapter8/chapter8.md:18-20](docs/chapter8/chapter8.md:18-20)

### 3. Special Network Architecture

We can design a specific neural network architecture for the Q-function that makes finding the optimal action analytically solvable. An example architecture:

```mermaid
graph LR
    S["State s"] --> NN["Neural Network"]
    NN --> Mu["μ(s): Vector"]
    NN --> Sigma["Σ(s): Matrix"]
    NN --> V["V(s): Scalar"]
    Mu --> Q["Q(s,a) = -((a-μ(s))ᵀ Σ(s) (a-μ(s))) + V(s)"]
    Sigma --> Q
    V --> Q
    A["Action a"] --> Q
```

With this architecture, the optimal action can be directly computed as a = μ(s), making the arg max operation trivial.

Sources: [docs/chapter8/chapter8.md:21-35](docs/chapter8/chapter8.md:21-35)

### 4. Actor-Critic Methods

Instead of adapting value-based methods, we can use actor-critic architectures that naturally handle continuous actions by using a policy network (actor) to directly output the action.

Sources: [docs/chapter8/chapter8.md:40-48](docs/chapter8/chapter8.md:40-48)

## Deep Deterministic Policy Gradient (DDPG)

DDPG is a policy-based algorithm specifically designed for continuous action spaces. It combines elements from DQN (experience replay and target networks) with policy gradient methods.

```mermaid
graph TD
    subgraph "DDPG Components"
        Deep["Deep: Uses neural networks"]
        Deterministic["Deterministic: Outputs specific actions<br/>(not probability distributions)"]
        PG["Policy Gradient: Updates policy<br/>directly using gradients"]
    end
```

The key characteristics of DDPG:
- Uses neural networks to handle complex state spaces
- Outputs deterministic actions suitable for continuous control
- Updates the policy at each step (unlike REINFORCE, which updates after episodes)

Sources: [docs/chapter12/chapter12.md:34-39](docs/chapter12/chapter12.md:34-39)

### Actor-Critic Architecture in DDPG

DDPG employs an actor-critic architecture:

```mermaid
graph TD
    S["State s"] --> Actor["Actor Network<br/>μ_θ(s): Policy Network"]
    S --> Critic["Critic Network<br/>Q_w(s,a): Q-Network"]
    Actor --> A["Continuous Action a"]
    A --> Critic
    Critic --> Q["Q-value"]
    Q --> LossActor["Actor Loss: -Q_w(s,μ_θ(s))"]
    LossActor --> UpdateActor["Update Actor (θ)"]
    S2["State s' (next state)"] --> TargetActor["Target Actor<br/>μ_θ̄(s')"]
    TargetActor --> A2["Next Action a'"]
    S2 --> TargetCritic["Target Critic<br/>Q_w̄(s',a')"]
    A2 --> TargetCritic
    TargetCritic --> QTarget["Q_target = r + γQ_w̄(s',μ_θ̄(s'))"]
    QTarget --> LossCritic["Critic Loss: (Q_w(s,a) - Q_target)²"]
    LossCritic --> UpdateCritic["Update Critic (w)"]
```

In this architecture:
- The **Actor** (policy network) directly outputs the continuous action given a state
- The **Critic** (Q-network) evaluates the quality of the state-action pair
- The actor tries to find actions that maximize the critic's evaluation
- The critic learns to accurately evaluate the expected future returns

Sources: [docs/chapter12/chapter12.md:46-56](docs/chapter12/chapter12.md:46-56)

### DDPG Training Process

DDPG employs several techniques from DQN:

1. **Experience Replay Buffer**: Stores experiences (s, a, r, s') to break correlations between consecutive samples
2. **Target Networks**: Maintains separate target networks for both actor and critic to stabilize training
3. **Exploration Noise**: Adds noise to actions during training to explore the action space

The key training steps:
- The critic is trained to minimize the mean squared error between its Q-value predictions and the target Q-values
- The actor is trained to maximize the critic's Q-value evaluations of its actions
- The target networks are gradually updated using soft updates

Sources: [docs/chapter12/chapter12.md:72-86](docs/chapter12/chapter12.md:72-86)

## Twin Delayed DDPG (TD3)

TD3 is an improved version of DDPG that addresses the problem of Q-value overestimation, which can lead to suboptimal policies.

```mermaid
graph TD
    Problem["DDPG Problem:<br/>Q-value overestimation"] --> TD3["TD3 Solutions"]
    TD3 --> Double["1. Clipped Double Q-learning<br/>Use minimum of two Q-networks"]
    TD3 --> Delayed["2. Delayed Policy Updates<br/>Update policy less frequently than Q-networks"]
    TD3 --> Smooth["3. Target Policy Smoothing<br/>Add noise to target actions"]
```

### TD3 Improvements

1. **Clipped Double Q-learning**: 
   - Maintains two Q-functions and uses the smaller Q-value for the target
   - This prevents overestimation bias in the Q-function

2. **Delayed Policy Updates**:
   - Updates the policy (and target networks) less frequently than the Q-function
   - Typically updates the policy once for every two Q-function updates

3. **Target Policy Smoothing**:
   - Adds noise to the target actions to make the policy more robust
   - Acts as a regularization technique by smoothing the Q-function along with changes in actions

Sources: [docs/chapter12/chapter12.md:89-118](docs/chapter12/chapter12.md:89-118)

## Neural Network Architecture for Continuous Actions

When designing neural networks for continuous action outputs, specific considerations are needed:

```mermaid
graph LR
    S["State Input"] --> NN["Neural Network Layers"]
    NN --> LastLayer["Output Layer"]
    LastLayer --> Activation["Activation Function"]
    Activation --> A["Continuous Action Output"]
    A --> Scale["Scale to Action Range<br/>[a_min, a_max]"]
```

For continuous actions, the common approach is to:
1. Use tanh activation on the output layer to bound outputs to [-1, 1]
2. Scale these outputs to the actual action range required by the environment
3. For multi-dimensional action spaces, output one value per dimension

For example, if a steering angle ranges from -30° to +30°, the network would output a value in [-1, 1] that is then scaled to the appropriate range.

Sources: [docs/chapter12/chapter12.md:25-31](docs/chapter12/chapter12.md:25-31)

## Exploration in Continuous Action Spaces

Unlike discrete actions where ε-greedy exploration is common, continuous action spaces typically use noise-based exploration:

```mermaid
graph LR
    Policy["Policy μ(s)"] --> Action["Deterministic Action a"]
    Noise["Exploration Noise"] --> AN["a + noise"]
    Action --> AN
    AN --> Environment["Environment"]
```

Common noise types:
- Gaussian noise: Simple uncorrelated noise with mean 0
- Ornstein-Uhlenbeck (OU) process: Time-correlated noise that produces more temporally coherent exploration

During training, the noise magnitude is typically decreased over time to transition from exploration to exploitation. During testing, no noise is added to evaluate the deterministic policy.

Sources: [docs/chapter12/chapter12.md:86-87](docs/chapter12/chapter12.md:86-87)

## Comparison Between Methods

When selecting an algorithm for continuous action control, several factors should be considered:

| Algorithm | Strengths | Weaknesses |
|-----------|-----------|------------|
| DQN + Sampling | Simple implementation | Limited precision |
| DQN + Special Architecture | Analytical solution | Restricts Q-function form |
| DDPG | Directly outputs actions | Sensitive to hyperparameters |
| TD3 | More stable than DDPG | More complex implementation |

In practice, TD3 generally outperforms DDPG in terms of stability and final performance, though it requires more computational resources due to the dual Q-networks.

Sources: [docs/chapter12/chapter12.md:118-129](docs/chapter12/chapter12.md:118-129)

---

# Page: Sparse Rewards

# Sparse Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter10/chapter10.md](docs/chapter10/chapter10.md)
- [docs/chapter10/chapter10_questions&keywords.md](docs/chapter10/chapter10_questions&keywords.md)
- [docs/img/ch10/10.1.png](docs/img/ch10/10.1.png)
- [docs/img/ch10/10.10.png](docs/img/ch10/10.10.png)
- [docs/img/ch10/10.2.png](docs/img/ch10/10.2.png)
- [docs/img/ch10/10.3.png](docs/img/ch10/10.3.png)
- [docs/img/ch10/10.4.png](docs/img/ch10/10.4.png)
- [docs/img/ch10/10.5.png](docs/img/ch10/10.5.png)
- [docs/img/ch10/10.6.png](docs/img/ch10/10.6.png)
- [docs/img/ch10/10.7.png](docs/img/ch10/10.7.png)
- [docs/img/ch10/10.8.png](docs/img/ch10/10.8.png)
- [docs/img/ch10/10.9a.png](docs/img/ch10/10.9a.png)

</details>



This page explains the concept of sparse rewards in reinforcement learning and techniques to address this challenge. In practical reinforcement learning applications, agents often face environments where rewards are infrequent, making it difficult to learn optimal behaviors. The sparse reward problem occurs when an agent receives feedback very rarely or only upon task completion, leaving it with minimal guidance during the learning process.

## The Problem of Sparse Rewards

In reinforcement learning, agents learn by receiving rewards for their actions. However, in many real-world scenarios, meaningful rewards are sparse - occurring infrequently or only upon completion of a complex sequence of actions.

```mermaid
graph LR
    A["Initial state"] --> B["Many actions..."]
    B --> C["...with no reward"]
    C --> D["Final state"]
    D --> E["Single reward"]
```

### Why Sparse Rewards Are Challenging

When rewards are sparse, agents face several difficulties:

1. **Exploration inefficiency** - The agent may need to try many action sequences before stumbling upon a reward
2. **Credit assignment** - Determining which actions in a long sequence contributed to eventual success
3. **Learning signal weakness** - Rare rewards provide insufficient guidance for policy improvement

Sources: [docs/chapter10/chapter10.md:1-5]

## Approaches to Solve Sparse Reward Problems

There are three primary directions to address sparse reward challenges:

```mermaid
graph TD
    A["Sparse Reward Solutions"] --> B["Reward Shaping"]
    A --> C["Curiosity-Driven Exploration"]
    A --> D["Curriculum Learning"]
    A --> E["Hierarchical Reinforcement Learning"]
```

Sources: [docs/chapter10/chapter10.md:6-7]

## 1. Reward Shaping

Reward shaping involves designing additional rewards to guide the agent's learning process beyond the true environment rewards.

### Concept and Implementation

The core idea is to provide supplemental rewards that encourage behaviors leading to successful task completion. These shaped rewards offer more frequent feedback, making learning more efficient.

```mermaid
graph LR
    A["Environment"] -- "True Reward (sparse)" --> B["Agent"]
    C["Reward Shaping Function"] -- "Additional Shaped Rewards (dense)" --> B
    B -- "Actions" --> A
    
    subgraph "Example: Shaped Rewards"
        D["Moving closer to goal (+)"]
        E["Collecting useful items (+)"]
        F["Wasting time (-)"]
        G["Taking damage (-)"]
    end
```

### Examples

**Example 1: Child Learning Analogy**  
A child who can either play or study faces a sparse reward problem. Playing gives immediate reward (+1) but eventually poor exam results (-100). Studying gives no immediate reward but leads to good grades (+100). Parents might shape rewards by offering candy for studying, creating immediate positive feedback.

**Example 2: VizDoom Game**  
In the VizDoom first-person shooter game, researchers designed additional rewards beyond the sparse game rewards (killing enemies or being killed):
- Losing health (negative reward)
- Decreasing ammunition (negative reward)
- Collecting supplies (positive reward)
- Staying in one place (negative reward)
- Moving (positive reward)

### Limitations

The main challenge with reward shaping is that it requires domain knowledge, and poorly designed rewards can lead to unintended behaviors. For example, in a robot task to thread a board through a pole, simply rewarding proximity to the pole might cause the robot to hit the pole with the board rather than threading it through.

Sources: [docs/chapter10/chapter10.md:8-26], [docs/img/ch10/10.1.png], [docs/img/ch10/10.2.png]

## 2. Curiosity-Driven Exploration

Curiosity-driven exploration addresses sparse rewards by motivating agents to explore novel or surprising states, creating an intrinsic reward system based on novelty.

### Intrinsic Curiosity Module (ICM)

The Intrinsic Curiosity Module provides intrinsic rewards based on the agent's inability to predict consequences of its actions. States that are harder to predict generate higher intrinsic rewards.

```mermaid
graph TD
    subgraph "Intrinsic Curiosity Module"
        A["State (s_t)"] --> FE1["Feature Extractor"]
        AC["Action (a_t)"] --> FM["Forward Model"]
        FE1 --> F1["Feature Vector φ(s_t)"]
        F1 --> FM
        
        NX["State (s_t+1)"] --> FE2["Feature Extractor"]
        FE2 --> F2["Feature Vector φ(s_t+1)"]
        
        FM --> P["Predicted Next State φ̂(s_t+1)"]
        
        P -- "Compare" --> R["Intrinsic Reward r_t^i"]
        F2 -- "Compare" --> R
        
        F1 --> IM["Inverse Model"]
        F2 --> IM
        IM --> PA["Predicted Action â_t"]
        
        AC -- "Train" --> IM
    end
    
    R --> TR["Total Reward = Environment Reward + Intrinsic Reward"]
```

The key components include:

1. **Feature Extractor**: Extracts relevant features from states, filtering out unimportant details like random background movements
2. **Forward Model**: Predicts the next state features based on current state and action
3. **Inverse Model**: Predicts the action taken between two states, helping focus on controllable aspects

The intrinsic reward is proportional to prediction error - the difference between predicted next state features and actual next state features. This encourages exploration of states where the agent's understanding is limited.

### Addressing Distractions

A naïve curiosity approach might be distracted by inherently unpredictable aspects of the environment (like leaves blowing in the wind). The inverse model helps mitigate this by training the feature extractor to focus on aspects relevant to the agent's actions and control, ignoring uncontrollable elements.

Sources: [docs/chapter10/chapter10.md:32-67], [docs/img/ch10/10.3.png], [docs/img/ch10/10.4.png], [docs/img/ch10/10.5.png]

## 3. Curriculum Learning

Curriculum learning involves training agents on progressively more difficult tasks, from simple to complex, similar to how humans learn.

### Concept

In curriculum learning, we design a sequence of tasks with increasing difficulty. By mastering simpler tasks first, the agent develops skills and knowledge needed for more complex challenges. This is particularly valuable in sparse reward settings.

```mermaid
graph LR
    A["Simple Task"] --> B["Medium Task"]
    B --> C["Difficult Task"]
    C --> D["Target Task"]
    
    subgraph "Learning Progression"
        E["Agent with no skills"] --> F["Agent with basic skills"]
        F --> G["Agent with intermediate skills"]
        G --> H["Agent with advanced skills"]
    end
```

### Examples

**Example 1: VizDoom**  
In the VizDoom competition, researchers implemented a curriculum with 8 levels. Monsters' speed and health were gradually increased across levels, creating a progression of challenges.

**Example 2: Robot Learning**  
For a robot learning to thread a board through a pole:
- Level 1: Board already on pole, just push down
- Level 2: Board slightly above pole, place and push
- Level 3: Board far from pole, navigate, place, and push

### Reverse Curriculum Generation

Reverse curriculum generation offers a systematic approach to curriculum design:

```mermaid
graph TD
    G["Goal State (s_g)"] --> S1["Sample States Near Goal"]
    S1 --> T["Agent Attempts to Reach Goal"]
    T --> F["Filter States by Reward"]
    F --> SM["Sample More Distant States"]
    SM --> T
    
    subgraph "State Filtering"
        R1["Remove too easy states (high reward)"]
        R2["Remove too difficult states (low reward)"]
        R3["Keep states with moderate challenge"]
    end
```

The process works as follows:
1. Start with the goal state (e.g., successfully threading a board)
2. Sample states close to the goal state
3. Let the agent try to reach the goal from these states
4. Remove states that are too easy (high reward) or too difficult (low reward)
5. Sample states further from goal and repeat

This approach automatically generates a curriculum of appropriately challenging tasks.

Sources: [docs/chapter10/chapter10.md:66-98], [docs/img/ch10/10.6.png], [docs/img/ch10/10.7.png], [docs/img/ch10/10.8.png]

## 4. Hierarchical Reinforcement Learning

Hierarchical Reinforcement Learning (HRL) decomposes complex tasks into hierarchies of simpler subtasks, with different levels of agents handling different levels of abstraction.

### Concept

In HRL, higher-level agents define goals or subgoals, while lower-level agents learn to achieve these subgoals. This hierarchical structure allows for more efficient exploration and learning in environments with sparse rewards.

```mermaid
graph TD
    H["High-Level Agent"] -- "Sets Vision/Goals" --> M["Mid-Level Agent"]
    M -- "Sets Specific Subgoals" --> L["Low-Level Agent"]
    
    L -- "Executes Actions" --> E["Environment"]
    E -- "Low-Level Rewards" --> L
    L -- "Goal Achievement" --> M
    M -- "Vision Achievement" --> H
    
    subgraph "University Example"
        P["President (sets publication targets)"]
        F["Professor (designs experiments)"]
        S["Student (executes experiments)"]
    end
    
    H -.-> P
    M -.-> F
    L -.-> S
```

### Example

Consider a university setting with the goal of entering the top 100 universities:
- **President (High-Level Agent)**: Sets vision (e.g., "professors must publish 3 journal papers yearly")
- **Professor (Mid-Level Agent)**: Plans experiments and assigns tasks to students
- **Student (Low-Level Agent)**: Executes experiments and produces results

Each level translates the vision from above into concrete goals for the level below. If lower-level agents cannot achieve their goals, higher-level agents receive negative feedback, encouraging more achievable goal setting.

### Adaptive Goal Setting

An important aspect of HRL is the ability to adapt goals. If a high-level agent changes its objective (e.g., a professor decides to become a YouTuber instead of publishing papers), the hierarchy can adapt by transferring skills and redefining subgoals.

### Game Examples

HRL has been successfully applied to:
- **Maze navigation**: High-level agent sets waypoints, low-level agent learns to reach them
- **Pendulum balancing**: High-level agent sets target positions, low-level agent controls the pendulum

Sources: [docs/chapter10/chapter10.md:102-132], [docs/img/ch10/10.9a.png], [docs/img/ch10/10.9b.png], [docs/img/ch10/10.10.png]

## Summary

Sparse rewards present a significant challenge in reinforcement learning. This page explored four approaches to address this challenge:

1. **Reward Shaping**: Designing additional rewards to guide the agent, requiring domain knowledge and careful design to avoid unintended behaviors
2. **Curiosity-Driven Exploration**: Using intrinsic motivation to encourage exploration of novel states, with mechanisms to focus on relevant novelty
3. **Curriculum Learning**: Training agents on progressively more difficult tasks, with reverse curriculum generation providing a systematic approach
4. **Hierarchical Reinforcement Learning**: Breaking complex tasks into hierarchies of simpler subtasks for more efficient learning

These approaches can be used individually or in combination to improve learning in environments with sparse rewards.

Sources: [docs/chapter10/chapter10.md:132-138]

---

# Page: Imitation Learning

# Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter11/chapter11.md](docs/chapter11/chapter11.md)

</details>



## Purpose and Scope

This document provides a technical overview of Imitation Learning (IL) methods in reinforcement learning systems. Imitation Learning addresses the challenge of training agents without explicit reward signals, instead relying on expert demonstrations. The document covers the fundamental principles and key approaches to imitation learning implemented within the easy-rl framework.

For information about standard reinforcement learning algorithms that rely on explicit reward functions, see [Reinforcement Learning Algorithms](#3).

Sources: [docs/chapter11/chapter11.md:3-5]()

## Introduction to Imitation Learning

Imitation Learning (also known as Learning from Demonstration, Apprenticeship Learning, or Learning by Watching) tackles the problem of training an agent when reward signals from the environment are unavailable. Instead, the agent learns by observing and mimicking expert demonstrations.

This approach is particularly valuable in scenarios where defining appropriate reward functions is difficult or impossible, such as:
- Self-driving vehicles
- Human-robot interaction
- Dialogue systems
- Complex games with sparse rewards

In these contexts, while explicit rewards are unavailable, demonstrations from experts (often humans) can be collected and leveraged to train an agent to perform similar behaviors.

```mermaid
graph TD
    subgraph "Standard Reinforcement Learning"
        A["Agent"] -->|"Takes actions"| B["Environment"]
        B -->|"Provides rewards"| A
        B -->|"Provides states"| A
    end
    
    subgraph "Imitation Learning"
        C["Agent"] -->|"Takes actions"| D["Environment"]
        D -->|"Provides states"| C
        E["Expert Demonstrations"] -->|"Guides learning"| C
    end
```
**Diagram: Comparison between Standard RL and Imitation Learning**

Sources: [docs/chapter11/chapter11.md:3-5]()

## Key Imitation Learning Approaches

The easy-rl framework implements two primary approaches to imitation learning:

1. Behavior Cloning (BC)
2. Inverse Reinforcement Learning (IRL)

These methods differ in how they utilize expert demonstrations and handle the learning process.

Sources: [docs/chapter11/chapter11.md:5]()

### Behavior Cloning

Behavior Cloning (BC) is the simplest approach to imitation learning, treating the problem as supervised learning. The agent learns a direct mapping from states to actions by mimicking the expert's behavior.

#### Process:
1. Collect state-action pairs from expert demonstrations
2. Train a policy network (actor) to predict the expert's actions given observed states
3. Use the trained policy to generate actions in new situations

```mermaid
flowchart LR
    subgraph "Behavior Cloning Process"
        A["Expert Demonstrations"] -->|"Collect state-action pairs"| B["Training Data (s, a)"]
        B -->|"Supervised Learning"| C["Policy Network"]
        D["New State"] -->|"Input"| C
        C -->|"Output"| E["Predicted Action"]
    end
```
**Diagram: Behavior Cloning Workflow**

#### Limitations:
1. **Distribution Shift**: The agent encounters states during testing that were not present in the expert demonstrations
2. **Compounding Errors**: Small prediction errors compound over time, leading to significantly different trajectories
3. **Lack of Prioritization**: The agent doesn't distinguish between critical and non-critical behaviors

Sources: [docs/chapter11/chapter11.md:7-18](), [docs/chapter11/chapter11.md:34-46]()

### Dataset Aggregation (DAgger)

Dataset Aggregation (DAgger) addresses the distribution shift problem in Behavior Cloning by iteratively collecting more comprehensive training data.

#### Process:
1. Train an initial policy using Behavior Cloning
2. Deploy the policy and collect new states that the agent encounters
3. Ask the expert to provide optimal actions for these new states
4. Aggregate the new data with the original dataset
5. Retrain the policy and repeat

```mermaid
flowchart TD
    A["Initial Expert Demonstrations"] -->|"Train"| B["Policy π₁"]
    B -->|"Execute"| C["Collect States"]
    C --> D["Expert Labels Actions for New States"]
    D -->|"Aggregate Data"| E["Enhanced Dataset"]
    E -->|"Retrain"| F["Policy π₂"]
    F -->|"Repeat Process"| C
```
**Diagram: Dataset Aggregation (DAgger) Process**

DAgger helps overcome distribution shift by incorporating expert feedback on states that the agent actually encounters during deployment, creating a more robust policy.

Sources: [docs/chapter11/chapter11.md:18-33]()

### Inverse Reinforcement Learning

Inverse Reinforcement Learning (IRL) takes a fundamentally different approach. Rather than directly mimicking expert actions, IRL attempts to infer the reward function that explains the expert's behavior.

#### Process:
1. Collect expert demonstrations (trajectories)
2. Infer a reward function that makes expert behavior optimal
3. Use standard reinforcement learning to optimize a policy for the inferred reward function

```mermaid
flowchart TD
    A["Expert Demonstrations"] -->|"Input"| B["Reward Function Inference"]
    C["Agent Demonstrations"] -->|"Input"| B
    B -->|"Output"| D["Inferred Reward Function R"]
    D -->|"Input to"| E["Standard RL Algorithm"]
    E -->|"Optimizes"| F["New Policy"]
    F -->|"Generates"| C
```
**Diagram: Inverse Reinforcement Learning Framework**

#### Advantages:
1. Can capture the underlying principles of expert behavior rather than surface-level actions
2. Often more robust to differences between the expert and agent
3. Can generalize better to new situations
4. Requires fewer demonstrations (sometimes just a handful of examples)

#### Technical Implementation:
IRL can be conceptualized as a form of Generative Adversarial Network (GAN), where:
- The reward function acts as the discriminator
- The policy/agent acts as the generator
- The expert demonstrations are the "real" data
- The agent-generated trajectories are the "fake" data

The process iteratively improves both the reward function (to better distinguish expert from agent behavior) and the policy (to better mimic expert behavior according to the current reward function).

Sources: [docs/chapter11/chapter11.md:50-86](), [docs/chapter11/chapter11.md:86-106]()

## Advanced Imitation Learning Techniques

### Third-Person Imitation Learning

Third-Person Imitation Learning extends traditional imitation learning to scenarios where the agent observes demonstrations from a perspective different from its own.

For example, a robot might learn by watching humans perform tasks from a third-person viewpoint rather than experiencing first-person demonstrations.

```mermaid
flowchart LR
    subgraph "Third-Person Imitation Learning"
        A["Third-Person Expert Demonstration"] -->|"Domain-Adversarial Training"| B["Feature Extractor"]
        C["First-Person Agent Experience"] -->|"Domain-Adversarial Training"| B
        B -->|"Extract"| D["Perspective-Invariant Features"]
        D -->|"Input to"| E["Policy Network"]
    end
```
**Diagram: Third-Person Imitation Learning Framework**

This technique leverages domain-adversarial training to create representations that are invariant to the perspective difference between the demonstrator and the agent.

Sources: [docs/chapter11/chapter11.md:118-136]()

### Applications to Sequence Generation

Imitation learning principles can be applied to sequence generation tasks such as text generation and conversational agents.

In this context:
- Each token/word is considered an action
- The sequence of tokens forms a trajectory
- Human-written text serves as expert demonstrations

```mermaid
flowchart TD
    subgraph "Imitation Learning for Text Generation"
        A["Human-Written Text"] -->|"Expert Demonstrations"| B["Sequence Generation Model"]
        C["Partial Sequence"] -->|"State"| B
        B -->|"Action (Next Token)"| D["Generated Text"]
        E["Discriminator"] -->|"Feedback on Realism"| B
    end
```
**Diagram: Imitation Learning Applied to Text Generation**

In this framework:
- Behavior cloning corresponds to maximum likelihood training
- Inverse reinforcement learning corresponds to sequence GAN approaches

Sources: [docs/chapter11/chapter11.md:139-143]()

## Practical Applications

### Self-Driving Vehicles

Imitation learning has been successfully applied to self-driving vehicles, where defining explicit reward functions is challenging. The agent learns different driving styles by observing human drivers.

Key applications include:
- Learning parking behaviors
- Navigation through complex environments
- Adapting to various driving styles and conditions

Notably, IRL techniques have been shown to learn different driving styles with very few demonstrations (often in single digits).

Sources: [docs/chapter11/chapter11.md:104-113]()

### Robotics

Imitation learning simplifies robot training by allowing:
- Learning from human demonstrations instead of explicit programming
- Physical guidance of robot movement
- Learning complex manipulation tasks

Examples include:
- Teaching robots to arrange dishes
- Pouring liquids into containers
- Sport movements like golf swings

Sources: [docs/chapter11/chapter11.md:116-117]()

## Comparison of Imitation Learning Approaches

| Approach | Supervision Type | Sample Efficiency | Robustness | Key Advantage | Main Limitation |
|----------|------------------|-------------------|------------|---------------|----------------|
| Behavior Cloning | Direct state-action mapping | High (with sufficient data) | Low | Simplicity | Distribution shift |
| DAgger | Interactive expert feedback | Medium | Medium | Addresses distribution shift | Requires interactive expert |
| Inverse RL | Inferred reward function | Low (many agent-environment interactions) | High | Captures underlying intentions | Computational complexity |
| Third-Person IL | Cross-perspective mapping | Medium | Medium | Learns from different viewpoints | Requires domain adaptation |

Sources: [docs/chapter11/chapter11.md:7-136]()

## Implementation Considerations

When implementing imitation learning systems within the easy-rl framework, consider:

1. **Data Collection**: How to efficiently collect expert demonstrations
2. **Feature Representation**: State representations that capture relevant information
3. **Policy Network Architecture**: Network structures appropriate for the specific domain
4. **Evaluation Metrics**: How to measure the quality of imitation without explicit rewards

The choice between behavior cloning and inverse reinforcement learning should be guided by:
- Available quantity of expert demonstrations
- Computational resources
- Need for robustness to domain shift
- Whether capturing underlying intentions is important

Sources: [docs/chapter11/chapter11.md:3-149]()

## Relationship to Other RL Approaches

```mermaid
graph TD
    A["Reinforcement Learning Approaches"] --> B["Reward-Based RL"]
    A --> C["Imitation Learning"]
    
    B --> D["Value-Based Methods"]
    B --> E["Policy-Based Methods"]
    B --> F["Actor-Critic Methods"]
    
    C --> G["Behavior Cloning"]
    C --> H["Inverse RL"]
    C --> I["Third-Person IL"]
    
    H -->|"After reward inference"| B
    
    D -.->|"For optimization"| H
    E -.->|"For optimization"| H
    F -.->|"For optimization"| H
```
**Diagram: Relationship Between Imitation Learning and Other RL Approaches**

Imitation learning bridges the gap between traditional supervised learning and reinforcement learning, offering solutions when rewards are unavailable but expert demonstrations exist.

Sources: [docs/chapter11/chapter11.md:3-5](), [docs/chapter11/chapter11.md:73-76]()

---

# Page: Multi-Agent Reinforcement Learning

# Multi-Agent Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter13/chapter13.md](docs/chapter13/chapter13.md)
- [docs/chapter13/img/13.1.png](docs/chapter13/img/13.1.png)
- [docs/chapter13/img/13.2.png](docs/chapter13/img/13.2.png)
- [docs/chapter13/img/13.3.png](docs/chapter13/img/13.3.png)
- [docs/chapter13/img/13.4.png](docs/chapter13/img/13.4.png)
- [docs/chapter13/img/13.5.png](docs/chapter13/img/13.5.png)
- [docs/chapter13/img/13.6.png](docs/chapter13/img/13.6.png)
- [docs/chapter13/img/13.7.png](docs/chapter13/img/13.7.png)
- [docs/chapter13/img/13.8.png](docs/chapter13/img/13.8.png)

</details>



This page provides a technical overview of Multi-Agent Reinforcement Learning (MARL) with a focus on the AlphaStar system as a comprehensive case study. It covers the environment design, network architecture, learning algorithms, and evaluation methods used in multi-agent systems.

For basic reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#3).

## 1. Introduction to Multi-Agent Reinforcement Learning

Multi-Agent Reinforcement Learning (MARL) extends the single-agent reinforcement learning paradigm to environments where multiple agents interact, either cooperatively, competitively, or both. MARL introduces several key challenges beyond single-agent RL:

- **Non-stationarity**: As agents learn and change their policies, the environment becomes non-stationary from each agent's perspective
- **Credit assignment**: Determining each agent's contribution to overall success
- **Partial observability**: Limited information about other agents' states and intentions
- **Strategic interactions**: Need to reason about other agents' behaviors and adapt accordingly

```mermaid
graph TD
    subgraph "Multi-Agent RL Framework"
        A["Agent 1"] --> E["Environment"]
        B["Agent 2"] --> E
        C["Agent N"] --> E
        E --> A
        E --> B
        E --> C
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 2. AlphaStar: A MARL Case Study

AlphaStar is a multi-agent reinforcement learning system developed by DeepMind to master the real-time strategy game StarCraft II. In January 2019, AlphaStar defeated professional players, and it was subsequently shown to outperform 99.8% of human players on the European server.

The AlphaStar system demonstrates several advanced MARL techniques:
- Handling complex, partially observable environments
- Managing large, structured action spaces
- Developing effective multi-agent training methodologies
- Combining supervised learning, reinforcement learning, and imitation learning

```mermaid
graph TD
    subgraph "AlphaStar System Overview"
        SL["Supervised Learning<br>From Human Data"] --> RL["Reinforcement Learning"]
        RL --> League["Multi-Agent League Training"]
        IL["Imitation Learning"] --> RL
        
        League --> MA["Main Agents"]
        League --> LE["League Exploiters"]
        League --> ME["Main Exploiters"]
        
        MA --> Performance["Tournament Performance"]
    end
    
    style SL fill:white,stroke:black
    style RL fill:white,stroke:black
    style IL fill:white,stroke:black
    style League fill:white,stroke:black
    style MA fill:white,stroke:black
    style LE fill:white,stroke:black
    style ME fill:white,stroke:black
    style Performance fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 3. Environment Design in MARL

The design of the environment representation is crucial for MARL systems. For AlphaStar, the environment (StarCraft II) is represented through:

### 3.1 State Representation

The state in AlphaStar is divided into four components:

1. **Entity Information**: Vector representations of all units, buildings, and other entities with their properties (health, level, position, cooldowns)
2. **Map Information**: Matrix representation of the global map state
3. **Player Data**: Scalar values representing player level, race, and other attributes
4. **Game Statistics**: Information about viewport position, game time, etc.

### 3.2 Action Space

AlphaStar's action space is structured into six interconnected components:

1. **Action Type**: The category of action to perform (move, attack, build, etc.)
2. **Selected Units**: The units that will execute the action
3. **Target**: The location or entity to target with the action
4. **Queued**: Whether to execute the action immediately or queue it
5. **Repeat**: Whether to repeat the previous action
6. **Delay**: How long to wait before the next action

```mermaid
graph TD
    subgraph "AlphaStar Action Space"
        AT["Action Type"] --> SU["Selected Units"]
        SU --> Target["Target<br>(Location or Entity)"]
        Target --> Q["Queued"]
        Q --> R["Repeat"]
        R --> D["Delay"]
    end
    
    style AT fill:white,stroke:black
    style SU fill:white,stroke:black
    style Target fill:white,stroke:black
    style Q fill:white,stroke:black
    style R fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 4. Network Architecture for MARL

AlphaStar uses a sophisticated neural network architecture to process the complex state representation and generate structured actions.

### 4.1 Input Processing

The network processes three main types of inputs:

1. **Scalar Features**: Processed using a multilayer perceptron (MLP) to create embeddings
2. **Entity Information**: Processed using a Transformer architecture to encode variable-length sets of entities
3. **Map Information**: Processed using a ResNet architecture to extract spatial features

### 4.2 Core Network

The core of the network is a deep LSTM that integrates the three types of processed inputs and maintains a memory of the game state over time.

### 4.3 Output Generation

The network generates actions in an autoregressive manner, where each component of the action depends on previous components:

1. **Action Type**: Generated using the LSTM output through a residual MLP with softmax
2. **Delay**: Generated based on action type and LSTM output
3. **Queued**: Generated based on delay, action type, and LSTM output
4. **Selected Units**: Generated using a pointer network that attends to entity embeddings
5. **Target Unit/Point**: Generated through either attention over entities or a deconvolutional residual network for spatial targeting

```mermaid
graph TD
    subgraph "AlphaStar Network Architecture"
        subgraph "Input Processing"
            SF["Scalar Features"] --> MLP["MLP"]
            EI["Entities"] --> TR["Transformer"]
            MI["Minimap"] --> RN["ResNet"]
        end
        
        MLP --> LSTM["Deep LSTM"]
        TR --> LSTM
        RN --> LSTM
        
        subgraph "Output Generation"
            LSTM --> AT["Action Type<br>Residual MLP"]
            AT --> D["Delay<br>MLP"]
            D --> Q["Queued<br>MLP"]
            Q --> SU["Selected Units<br>Pointer Network"]
            SU --> TG["Target<br>(Unit or Point)"]
        end
    end
    
    style SF fill:white,stroke:black
    style EI fill:white,stroke:black
    style MI fill:white,stroke:black
    style MLP fill:white,stroke:black
    style TR fill:white,stroke:black
    style RN fill:white,stroke:black
    style LSTM fill:white,stroke:black
    style AT fill:white,stroke:black
    style D fill:white,stroke:black
    style Q fill:white,stroke:black
    style SU fill:white,stroke:black
    style TG fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 5. Learning Algorithms for MARL

AlphaStar employs a combination of learning algorithms to achieve high performance:

### 5.1 Supervised Learning

Initially, AlphaStar is trained using supervised learning on human replay data. This provides a good initialization for the policy by minimizing the KL divergence between the model's output and human actions.

### 5.2 Reinforcement Learning

AlphaStar uses an actor-critic architecture with policy gradient methods:

- The **policy network** (actor) outputs action probabilities: π(a_t|s_t)
- The **value network** (critic) estimates expected rewards: V(s_t) = E[∑r_t']

The advantage function helps determine how much better an action is compared to the average action:
A(s_t, a_t) = [r(s_t, a_t) + V(s_{t+1})] - V(s_t)

AlphaStar implements UPGO (Upgoing Policy Update) which uses an iterative variable G_t to incorporate optimistic future information:

G_t = r_t + G_{t+1} if Q(s_{t+1}, a_{t+1}) ≥ V(s_{t+1})
G_t = r_t + V(s_{t+1}) otherwise

V-trace is used to limit importance sampling ratios when using off-policy data.

### 5.3 Imitation Learning

AlphaStar incorporates imitation learning by adding supervised learning losses and human statistics as inputs to both the policy and value networks. This helps keep the agent's behavior grounded in human strategies.

### 5.4 Multi-Agent Learning (League Training)

A key innovation in AlphaStar is its league training system, which creates a diverse set of agents:

| Agent Type | Purpose | Opponent Selection | Archiving Criteria |
|------------|---------|-------------------|-------------------|
| Main Agent | The agent being trained | 50% from league (prioritizing those that beat it), 35% self-play, 15% from exploiters | - |
| League Exploiter | Beat all agents in the league | Trains against all agents in the league | Archives after beating all agents with 70% win rate or after 2×10^9 steps |
| Main Exploiter | Beat current main agents | Selects from main agents with >10% win probability | Archives after beating all three main agents with 70% win rate or after 4×10^9 steps |

This league system creates a form of auto-curricula where agents continuously adapt to each other, avoiding local optima and developing robust strategies.

```mermaid
graph TD
    subgraph "AlphaStar League Training System"
        MA1["Main Agent 1"] --> League["League of Agents"]
        MA2["Main Agent 2"] --> League
        MA3["Main Agent 3"] --> League
        
        ME["Main Exploiter"] --> MA1
        ME --> MA2
        ME --> MA3
        
        LE["League Exploiter"] --> League
        
        League --> Archive["Agent Archive"]
        ME -- "archive when successful" --> Archive
        LE -- "archive when successful" --> Archive
        
        Archive --> NewOpponents["New Opponents"]
        NewOpponents --> MA1
        NewOpponents --> MA2
        NewOpponents --> MA3
    end
    
    style MA1 fill:white,stroke:black
    style MA2 fill:white,stroke:black
    style MA3 fill:white,stroke:black
    style ME fill:white,stroke:black
    style LE fill:white,stroke:black
    style League fill:white,stroke:black
    style Archive fill:white,stroke:black
    style NewOpponents fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 6. Evaluation and Results

AlphaStar demonstrated remarkable performance:

- Reached "Grandmaster" level (top competitive tier)
- Defeated professional players in exhibition matches
- Achieved higher performance than 99.8% of active human players

Key evaluation metrics included:
- Win rates between different races
- Actions per minute (APM)
- Performance in ablation studies

### 6.1 Ablation Studies

Experiments showed the importance of different components:

- Human data usage was crucial - without supervised learning initialization, performance dropped dramatically
- League training was essential for developing robust strategies
- Both reinforcement learning and imitation learning contributed significantly to performance

```mermaid
graph LR
    subgraph "AlphaStar Performance Factors"
        HD["Human Data"] --> Performance
        SL["Supervised Learning"] --> Performance
        RL["Reinforcement Learning"] --> Performance
        IL["Imitation Learning"] --> Performance
        LT["League Training"] --> Performance
        
        Performance --> Rating["Competitive Rating"]
    end
    
    style HD fill:white,stroke:black
    style SL fill:white,stroke:black
    style RL fill:white,stroke:black
    style IL fill:white,stroke:black
    style LT fill:white,stroke:black
    style Performance fill:white,stroke:black
    style Rating fill:white,stroke:black
```

Sources: docs/chapter13/chapter13.md

## 7. Key Challenges and Solutions in MARL

Multi-agent reinforcement learning presents several unique challenges:

### 7.1 Non-stationarity

**Challenge**: As agents learn, they change their policies, making the environment non-stationary from other agents' perspectives.

**Solution**: AlphaStar's league training system creates a diverse set of opponents, forcing agents to develop robust strategies that work against a variety of policies.

### 7.2 Exploration-Exploitation Balance

**Challenge**: Striking the right balance between exploring new strategies and exploiting known good strategies.

**Solution**: The mix of main agents, league exploiters, and main exploiters creates a natural exploration mechanism where different agents specialize in different aspects of strategy.

### 7.3 Credit Assignment

**Challenge**: Determining each agent's contribution to overall success in cooperative settings.

**Solution**: While AlphaStar primarily addresses competitive settings, its value function helps assess the contribution of individual actions to overall success.

### 7.4 Scalability

**Challenge**: MARL systems often require enormous computational resources.

**Solution**: AlphaStar used 32 TPUs per agent for 44 days of training, creating nearly 900 different game-playing agents. This highlights the substantial computational requirements for advanced MARL systems.

## 8. Conclusion

Multi-Agent Reinforcement Learning represents a significant advancement in AI capabilities, allowing systems to handle complex, interactive environments. AlphaStar demonstrates that combining supervised learning, reinforcement learning, imitation learning, and innovative multi-agent training approaches can achieve superhuman performance in challenging domains.

The techniques developed for AlphaStar have broader implications for real-world multi-agent systems such as traffic management, financial markets, and multi-robot coordination.

Sources: docs/chapter13/chapter13.md

---

# Page: Practical Implementations

# Practical Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)

</details>



This document provides an overview of the practical projects and code implementations available in the EasyRL repository. These projects serve as hands-on demonstrations of how to apply various reinforcement learning algorithms to classic control problems. For theoretical algorithm explanations, see [Reinforcement Learning Algorithms](#3).

Sources: [docs/chapter3/project1.md](), [docs/chapter7/project2.md](), [docs/chapter12/project3.md]()

## Project Overview and Structure

The EasyRL repository includes three main practical projects that demonstrate reinforcement learning algorithms applied to OpenAI Gym environments:

| Project | Environment | Algorithm | State Space | Action Space |
|---------|-------------|-----------|------------|--------------|
| CliffWalking | CliffWalking-v0 | Q-Learning | Discrete | Discrete |
| CartPole | CartPole-v0 | Deep Q-Network (DQN) | Continuous | Discrete |
| Pendulum | Pendulum-v0 | Policy-Based Methods (DDPG) | Continuous | Continuous |

These projects follow a consistent implementation structure:

```mermaid
graph TD
    A["Environment Setup"] --> B["Agent Initialization"]
    B --> C["Training Loop"]
    C --> D["Agent-Environment Interaction"]
    D --> E["State Observation"]
    E --> F["Action Selection"]
    F --> G["Environment Step"]
    G --> H["Reward Collection"]
    H --> I["Agent Learning/Update"]
    I --> D
    C --> J["Evaluation & Visualization"]
```

Title: Common Implementation Structure for RL Projects

Sources: [docs/chapter3/project1.md:25-57](), [docs/chapter7/project2.md:22-53](), [docs/chapter12/project3.md:21-52]()

## Project 1: CliffWalking (Q-Learning)

Project 1 implements Q-learning to solve the CliffWalking-v0 environment, demonstrating reinforcement learning for path planning problems.

### Environment Description

CliffWalking-v0 is a 4×12 grid world environment where the agent starts at the bottom-left corner and must navigate to the bottom-right corner goal while avoiding a cliff along the bottom edge:

```mermaid
graph LR
    subgraph "CliffWalking-v0 Environment"
        S["Start (0)"] --> P["Path (states 0-47)"]
        P --> G["Goal (47)"]
        C["Cliff Region"] -.-> R["Reward: -100"]
    end
```

Title: CliffWalking Environment Overview

- **State space**: 48 discrete states (0-47)
- **Action space**: 4 discrete actions (up, right, down, left)
- **Reward structure**:
  - -1 for each step
  - -100 for falling off the cliff
  - The episode terminates upon reaching the goal or falling
- **Optimal performance**: -13 reward per episode (minimum path length)

Sources: [docs/chapter3/project1.md:5-23]()

### Implementation Framework

The Q-learning implementation uses a tabular approach with the following structure:

```mermaid
graph TD
    subgraph "Q-Learning Implementation"
        Q["Q-Table"] --> EG["ε-greedy Policy"]
        EG --> A["Action Selection"]
        A --> R["Environment Response"]
        R --> U["Q-Value Update"]
        U --> Q
    end
```

Title: Q-Learning Algorithm Flow

The training interface follows this pattern:

```python
# Initialize environment and agent
env = gym.make("CliffWalking-v0")
env = CliffWalkingWapper(env)
agent = QLearning(state_dim=env.observation_space.n, 
                  action_dim=env.action_space.n,
                  learning_rate=cfg.policy_lr, gamma=cfg.gamma)

# Training loop
for i_ep in range(cfg.train_eps):
    state = env.reset()
    ep_reward = 0
    while True:
        action = agent.choose_action(state)  # ε-greedy policy
        next_state, reward, done, _ = env.step(action)
        agent.update(state, action, reward, next_state, done)
        state = next_state
        ep_reward += reward
        if done:
            break
    # Track rewards and metrics
```

Key implementation considerations:
- The `ε-greedy` policy balances exploration and exploitation
- Epsilon should decay over time to reduce exploration as learning progresses
- During evaluation, the agent uses greedy action selection (no exploration)

Sources: [docs/chapter3/project1.md:25-57](), [docs/chapter3/project1.md:68-73]()

## Project 2: CartPole (Deep Q-Network)

Project 2 implements Deep Q-Network (DQN) to solve the CartPole-v0 environment, demonstrating the extension of Q-learning to continuous state spaces using neural networks.

### Environment Description

CartPole-v0 is a classic control problem where a pole is attached to a cart that can move horizontally:

```mermaid
graph TD
    subgraph "CartPole-v0 Environment"
        CART["Cart"] --- POLE["Pole"]
        CART --> AL["Action: Left (0)"]
        CART --> AR["Action: Right (1)"]
        GOAL["Goal: Keep pole upright"]
    end
```

Title: CartPole Environment Overview

- **State space**: 4-dimensional continuous (cart position, cart velocity, pole angle, pole velocity)
- **Action space**: 2 discrete actions (push left or right)
- **Reward**: +1 for each time step the pole remains upright
- **Termination conditions**: Pole angle exceeds threshold, cart position exceeds bounds, or 200 steps completed
- **Optimal performance**: 200 reward per episode

Sources: [docs/chapter7/project2.md:5-11](), [docs/chapter7/img/p1.png]()

### Implementation Framework

DQN extends Q-learning by using neural networks to approximate the Q-function:

```mermaid
graph TD
    subgraph "DQN Architecture"
        S["State"] --> PN["Policy Network"]
        PN --> Q["Q-values"]
        
        M["Experience Memory"] --> B["Batch Sampling"]
        B --> T["Training"]
        
        TN["Target Network"] -.-> T
        T --> U["Update Policy Net"]
        U -.-> SU["Periodic Sync"]
        SU -.-> TN
    end
```

Title: DQN Component Interaction

The training interface follows this pattern:

```python
# Initialize environment and agent
env = gym.make('CartPole-v0')
n_states = env.observation_space.shape[0]
n_actions = env.action_space.n
agent = DQN(n_states, n_actions, ...)

# Training loop
for i_episode in range(cfg.max_episodes):
    state = env.reset()
    for i_step in range(cfg.max_steps):
        action = agent.select_action(state)
        next_state, reward, done, _ = env.step(action)
        agent.memory.push(state, action, reward, next_state, done)
        state = next_state
        agent.update()  # Update policy network
        if done:
            break
    
    # Update target network periodically
    if i_episode % cfg.target_update == 0:
        agent.target_net.load_state_dict(agent.policy_net.state_dict())
```

Key implementation considerations:
- Double DQN is recommended to reduce overestimation bias
- The target network stabilizes learning by providing consistent targets
- Experience replay breaks correlations between consecutive samples
- Target network update frequency is a critical hyperparameter

Sources: [docs/chapter7/project2.md:22-53](), [docs/chapter7/img/p1.png](), [docs/chapter7/img/p2.png]()

## Project 3: Pendulum (Policy-Based Methods)

Project 3 implements policy-based methods, particularly DDPG (Deep Deterministic Policy Gradient), for solving the Pendulum-v0 environment, demonstrating reinforcement learning for continuous action spaces.

### Environment Description

Pendulum-v0 involves controlling a pendulum to keep it upright, starting from a random position:

```mermaid
graph TD
    subgraph "Pendulum-v0 Environment"
        P["Pendulum"] 
        S["Random Start Position"] --> P
        P --> G["Goal: Upright Position"]
        P --> A["Continuous Action: -2 to 2"]
    end
```

Title: Pendulum Environment Overview

- **State space**: 3-dimensional continuous (sin(θ), cos(θ), angular velocity)
- **Action space**: 1-dimensional continuous (torque between -2 and 2)
- **Reward**: Ranges from -16.27 (worst) to 0 (best), based on position and velocity
- **Episode length**: Fixed number of steps

Sources: [docs/chapter12/project3.md:3-9](), [docs/chapter12/img/image-20200820174814084.png]()

### Implementation Framework

DDPG combines policy gradient and Q-learning approaches, making it suitable for continuous action spaces:

```mermaid
graph TD
    subgraph "DDPG Architecture"
        S["State"] --> AN["Actor Network"]
        AN --> A["Action"]
        A --> N["Exploration Noise"]
        N --> FA["Final Action"]
        
        S --> CN["Critic Network"]
        A --> CN
        CN --> Q["Q-value"]
        
        TAN["Target Actor"] -.-> AN
        TCN["Target Critic"] -.-> CN
    end
```

Title: DDPG Component Interaction

The training interface follows a similar pattern to DQN but with modifications for continuous actions:

```python
# Initialize environment and agent
env = gym.make('Pendulum-v0')
n_states = env.observation_space.shape[0]
agent = DDPG(n_states, ...)

# Training loop
for i_episode in range(cfg.max_episodes):
    state = env.reset()
    for i_step in range(cfg.max_steps):
        action = agent.select_action(state)  # Includes exploration noise
        next_state, reward, done, _ = env.step(action)
        agent.memory.push(state, action, reward, next_state, done)
        state = next_state
        agent.update()  # Update both actor and critic
        if done:
            break
```

Key implementation considerations:
- Action range normalization is crucial (tanh activation scaled to [-2, 2])
- Ornstein-Uhlenbeck noise is recommended for temporally correlated exploration
- Soft updates for target networks improve stability
- The action space being continuous requires specialized network architectures

Sources: [docs/chapter12/project3.md:21-52](), [docs/chapter12/project3.md:75-78]()

## Common Implementation Patterns

All three projects share several implementation patterns that form the foundation of practical reinforcement learning:

### Agent-Environment Interaction

```mermaid
graph LR
    subgraph "Core Interaction Loop"
        S["State"] --> A["Agent"]
        A --> AC["Action"]
        AC --> E["Environment"]
        E --> R["Reward"]
        E --> NS["Next State"]
        R --> A
        NS --> A
    end
```

Title: Agent-Environment Interaction Loop

### Training Monitoring and Visualization

Each project implements consistent performance tracking:

1. **Rewards per episode**: Raw rewards earned in each training episode
2. **Moving average rewards**: Smoothed metric using exponential averaging (e.g., `ma_rewards.append(0.9*ma_rewards[-1]+0.1*ep_reward)`)
3. **Steps per episode**: Number of steps completed before termination

```mermaid
graph TD
    subgraph "Performance Monitoring"
        TR["Training Results"] --> RP["Raw Rewards Plot"]
        TR --> MA["Moving Average Plot"]
        TR --> SP["Steps per Episode Plot"]
        
        EV["Evaluation Results"] --> ERP["Eval Rewards Plot"]
        EV --> EMA["Eval Moving Avg Plot"]
        EV --> ESP["Eval Steps Plot"]
    end
```

Title: Training and Evaluation Visualization Framework

Sources: [docs/chapter3/project1.md:47-56](), [docs/chapter7/project2.md:42-52](), [docs/chapter12/project3.md:41-51]()

## TensorBoard Integration

All projects support TensorBoard for advanced visualization and monitoring of training progress:

```python
# Example TensorBoard integration
from torch.utils.tensorboard import SummaryWriter
writer = SummaryWriter(log_dir)

# In training loop
writer.add_scalar("rewards", ep_reward, i_episode)
writer.add_scalar("ma_rewards", ma_rewards[-1], i_episode)
writer.add_scalar("steps", i_step, i_episode)
```

This provides an interactive dashboard for tracking metrics across training episodes and comparing different hyperparameter configurations.

Sources: [docs/chapter7/project2.md:73-75](), [docs/chapter12/project3.md:71-73]()

## Conclusion

The practical implementations in EasyRL provide a structured approach to applying reinforcement learning algorithms to classic control problems. These projects demonstrate the progression from tabular methods to deep learning approaches and from discrete to continuous action spaces, offering hands-on experience with the full reinforcement learning pipeline from environment setup to performance evaluation.

---

# Page: Project 1: CliffWalking

# Project 1: CliffWalking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/assets/cliffwalking_1.png](docs/chapter3/assets/cliffwalking_1.png)
- [docs/chapter3/assets/cliffwalking_2.png](docs/chapter3/assets/cliffwalking_2.png)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)

</details>



This document provides a comprehensive guide to implementing Q-learning to solve the CliffWalking problem. It covers the problem definition, environment setup, algorithm implementation, and expected results. The focus is on understanding how Q-learning can be applied to path planning problems.

## Overview

The CliffWalking project demonstrates the application of reinforcement learning, specifically Q-learning, to solve a path planning problem. This project serves as an introduction to reinforcement learning concepts through a simplified motion planning scenario.

Reinforcement learning has significant applications in motion planning, path finding, and decision-making. This project abstracts and simplifies single-agent motion planning to demonstrate the fundamental principles.

Sources: [docs/chapter3/project1.md:1-3]()

## CliffWalking Environment

The CliffWalking-v0 is an OpenAI Gym environment that presents a grid-world navigation challenge.

### Environment Description

- Grid Size: 4 × 12 grid world
- Start Position: Bottom-left corner (position 36)
- Goal Position: Bottom-right corner (position 47)
- Actions: The agent can move in four directions:
  - 0: Up
  - 1: Right
  - 2: Down
  - 3: Left
- State Space: Positions 0-47 (total of 48 states)
- Reward Structure:
  - Each step: -1 reward
  - Falling off cliff: -100 reward and return to start position
  - Reaching the goal: Episode ends, accumulated reward is the sum of all steps

### Environment Visualization

```mermaid
graph TB
    subgraph "CliffWalking-v0 Environment"
        Start["Start Position (36)"]
        Goal["Goal Position (47)"]
        
        subgraph "Grid Layout"
            direction LR
            0["0"] --- 1["1"] --- 2["2"] --- 3["3"] --- 4["4"] --- 5["5"] --- 6["6"] --- 7["7"] --- 8["8"] --- 9["9"] --- 10["10"] --- 11["11"]
            12["12"] --- 13["13"] --- 14["14"] --- 15["15"] --- 16["16"] --- 17["17"] --- 18["18"] --- 19["19"] --- 20["20"] --- 21["21"] --- 22["22"] --- 23["23"]
            24["24"] --- 25["25"] --- 26["26"] --- 27["27"] --- 28["28"] --- 29["29"] --- 30["30"] --- 31["31"] --- 32["32"] --- 33["33"] --- 34["34"] --- 35["35"]
            36["36"] --- 37["37"] --- 38["38"] --- 39["39"] --- 40["40"] --- 41["41"] --- 42["42"] --- 43["43"] --- 44["44"] --- 45["45"] --- 46["46"] --- 47["47"]
            
            style 36 fill:#f9f,stroke:#333,stroke-width:2px
            style 47 fill:#f9f,stroke:#333,stroke-width:2px
            style 37 fill:#f66,stroke:#333,stroke-width:2px
            style 38 fill:#f66,stroke:#333,stroke-width:2px
            style 39 fill:#f66,stroke:#333,stroke-width:2px
            style 40 fill:#f66,stroke:#333,stroke-width:2px
            style 41 fill:#f66,stroke:#333,stroke-width:2px
            style 42 fill:#f66,stroke:#333,stroke-width:2px
            style 43 fill:#f66,stroke:#333,stroke-width:2px
            style 44 fill:#f66,stroke:#333,stroke-width:2px
            style 45 fill:#f66,stroke:#333,stroke-width:2px
            style 46 fill:#f66,stroke:#333,stroke-width:2px
        end
        
        Start --> Goal
        
        Constraints["<b>Constraints:</b><br/>- Agent cannot move out of grid<br/>- Falling off cliff returns agent to start<br/>- Optimal path reward: -13"]
    end
```

The red cells (37-46) represent the cliff area. If the agent enters any of these cells, it receives a -100 reward and is immediately returned to the start position.

The objective is to learn a policy that guides the agent from the start to the goal position while avoiding the cliff. The optimal policy would take the agent around the cliff (going up and then right) rather than risking falling off, which would result in a reward of -13.

Sources: [docs/chapter3/project1.md:5-23]()

## Q-learning Algorithm

Q-learning is a value-based reinforcement learning algorithm that learns the quality of actions in each state, represented by a Q-value. The algorithm learns an optimal policy by iteratively updating Q-values based on the rewards received and the estimated future rewards.

### Algorithm Components

```mermaid
flowchart TD
    subgraph "Q-learning Algorithm Components"
        Q["Q-table: Q(s,a)"]
        Policy["Policy: ε-greedy"]
        LearningRate["Learning Rate: α"]
        DiscountFactor["Discount Factor: γ"]
        ExplorationRate["Exploration Rate: ε"]
    end
    
    subgraph "Update Rule"
        direction LR
        Update["Q(s,a) ← Q(s,a) + α[r + γ max(Q(s',a')) - Q(s,a)]"]
    end
    
    Q -->|"Used to select actions"| Policy
    Policy -->|"Balances exploration vs exploitation"| ExplorationRate
    Update -->|"Controls learning speed"| LearningRate
    Update -->|"Determines importance of future rewards"| DiscountFactor
```

### Algorithm Workflow

```mermaid
sequenceDiagram
    participant Agent as "QLearning Agent"
    participant Env as "CliffWalking Environment"
    
    Note over Agent,Env: Training Loop
    
    loop For each episode
        Agent->>Env: Reset environment
        Env->>Agent: Return initial state
        
        loop Until episode ends
            Agent->>Agent: Choose action using ε-greedy
            Agent->>Env: Take action a
            Env->>Agent: Return next state s', reward r, done flag
            Agent->>Agent: Update Q-value: Q(s,a) ← Q(s,a) + α[r + γ max(Q(s',a')) - Q(s,a)]
            Agent->>Agent: s ← s'
            
            opt If done
                break
            end
        end
        
        Agent->>Agent: Decay exploration rate ε
    end
```

### ε-greedy Strategy

The ε-greedy strategy balances exploration and exploitation:
- With probability ε: Choose a random action (exploration)
- With probability 1-ε: Choose the action with highest Q-value (exploitation)

During training, ε typically starts high (e.g., 0.9) and gradually decays over time to favor exploitation as the agent learns better Q-values.

During testing, ε is set to 0 to always choose the action with the highest Q-value.

Sources: [docs/chapter3/project1.md:69-71]()

## Implementation Structure

The implementation follows a standard reinforcement learning structure with an environment, an agent, and a training loop.

### System Architecture

```mermaid
classDiagram
    class CliffWalkingWrapper {
        +reset()
        +step(action)
        +render()
    }
    
    class QLearning {
        -state_dim
        -action_dim
        -learning_rate
        -gamma
        -epsilon
        -q_table
        +choose_action(state)
        +sample(state)
        +predict(state)
        +update(state, action, reward, next_state, done)
    }
    
    class TrainingLoop {
        +run(agent, env, cfg)
    }
    
    TrainingLoop --> CliffWalkingWrapper : uses
    TrainingLoop --> QLearning : uses
    QLearning --> CliffWalkingWrapper : interacts with
```

### Basic Training Interface

The training process consists of initializing the environment and agent, then running a loop of episodes where the agent interacts with the environment and learns from the experiences.

```python
# Initialize environment and agent
env = gym.make("CliffWalking-v0")  # 0 up, 1 right, 2 down, 3 left
env = CliffWalkingWapper(env)
agent = QLearning(
    state_dim=env.observation_space.n,
    action_dim=env.action_space.n,
    learning_rate=cfg.policy_lr,
    gamma=cfg.gamma,)
rewards = []  
ma_rewards = [] # moving average reward

# Training loop
for i_ep in range(cfg.train_eps):
    ep_reward = 0
    state = env.reset()
    while True:
        action = agent.choose_action(state)
        next_state, reward, done, _ = env.step(action)
        agent.update(state, action, reward, next_state, done)
        state = next_state
        ep_reward += reward
        if done:
            break
    # Record and process rewards
    rewards.append(ep_reward)
    if ma_rewards:
        ma_rewards.append(ma_rewards[-1]*0.9+ep_reward*0.1)
    else:
        ma_rewards.append(ep_reward)
    print("Episode:{}/{}: reward:{:.1f}".format(i_ep+1, cfg.train_eps,ep_reward))
```

The key components of the code are:
1. Environment initialization - Creates the CliffWalking environment
2. Agent initialization - Creates a Q-learning agent with parameters
3. Training loop - For each episode:
   - Reset the environment
   - Agent chooses actions and interacts with environment
   - Agent updates Q-values based on rewards and transitions
   - Track rewards for plotting

Sources: [docs/chapter3/project1.md:25-57]()

## Expected Results

The project requires training a Q-learning agent to solve the CliffWalking problem and visualizing the learning progress through reward plots.

### Performance Metrics

The optimal solution to the CliffWalking problem should have a total reward of -13 per episode, which corresponds to taking the shortest path from start to goal while avoiding the cliff.

The training progress should show:
1. Initial episodes with low rewards (possibly -100 or lower) due to random exploration
2. Gradual improvement as the agent learns to avoid the cliff
3. Eventual convergence to reward values close to -13 as the agent finds the optimal path

### Expected Visualizations

Two key visualizations are expected:
1. Episode rewards: Shows the raw reward for each episode
2. Moving average rewards: Shows a smoothed version of rewards to better visualize trends

Examples of these visualizations:

```mermaid
xychart-beta
    title "Expected Reward Curve"
    x-axis [0, 50, 100, 150, 200, 250, 300]
    y-axis "Reward" [-100, -80, -60, -40, -20, -13]
    line [
        [-95, -80, -65, -40, -30, -20, -13]
    ]
```

```mermaid
xychart-beta
    title "Expected Moving Average Reward Curve"
    x-axis [0, 50, 100, 150, 200, 250, 300]
    y-axis "Moving Average Reward" [-100, -80, -60, -40, -20, -13]
    line [
        [-95, -85, -70, -55, -35, -20, -15]
    ]
```

Sources: [docs/chapter3/project1.md:59-66]()

## Implementation Considerations

### Key Parameters

For successful implementation, attention should be paid to these key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| Learning rate (α) | Controls how quickly new information overwrites old information | 0.1 to 0.5 |
| Discount factor (γ) | Determines importance of future rewards | 0.9 to 0.99 |
| Exploration rate (ε) | Controls exploration vs. exploitation | Start: 0.9 to 1.0, End: 0.01 to 0.1 |
| ε decay rate | How quickly to reduce exploration | Depends on number of episodes |

### Epsilon-Greedy Decay

The exploration rate (ε) should decay over time to transition from exploration to exploitation. Common decay strategies include:
- Linear decay: `ε = max(ε_min, ε - ε_decay)`
- Exponential decay: `ε = max(ε_min, ε * ε_decay)`

A properly tuned ε-decay rate is crucial for the agent to learn effectively.

### Action Selection Functions

The agent should implement two action selection functions:
1. `sample()` - Used during training, implements ε-greedy strategy
2. `predict()` - Used during testing, always selects action with highest Q-value

When multiple actions have the same maximum Q-value, randomly select one of them to break ties.

Sources: [docs/chapter3/project1.md:69-73]()

## Conclusion

The CliffWalking project demonstrates the application of Q-learning to a simple but illustrative path planning problem. Through this project, you'll gain hands-on experience with:

1. Q-learning algorithm implementation
2. ε-greedy exploration strategy
3. Reward tracking and visualization
4. Hyperparameter tuning for reinforcement learning

Successfully completing this project provides a foundation for understanding more complex reinforcement learning algorithms and applications covered in subsequent chapters.

---

# Page: Project 2: CartPole

# Project 2: CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)
- [notebooks/A2C.ipynb](notebooks/A2C.ipynb)
- [notebooks/DDPG.ipynb](notebooks/DDPG.ipynb)
- [notebooks/DQN.ipynb](notebooks/DQN.ipynb)
- [notebooks/DoubleDQN.ipynb](notebooks/DoubleDQN.ipynb)
- [notebooks/DuelingDQN.ipynb](notebooks/DuelingDQN.ipynb)
- [notebooks/MonteCarlo.ipynb](notebooks/MonteCarlo.ipynb)
- [notebooks/NoisyDQN.ipynb](notebooks/NoisyDQN.ipynb)
- [notebooks/PER_DQN.ipynb](notebooks/PER_DQN.ipynb)
- [notebooks/PPO.ipynb](notebooks/PPO.ipynb)
- [notebooks/PolicyGradient.ipynb](notebooks/PolicyGradient.ipynb)
- [notebooks/common/multiprocessing_env.py](notebooks/common/multiprocessing_env.py)

</details>



This page provides a detailed walkthrough for implementing Deep Q-Network (DQN) to solve the CartPole-v0 environment. The project focuses on using value-based reinforcement learning methods with neural networks to handle continuous state spaces in a classic control problem.

## 1. Environment Overview

CartPole-v0 is a classic control problem in OpenAI Gym where the goal is to balance a pole attached to a moving cart. The system is controlled by applying a force of +1 or -1 to the cart, corresponding to pushing right or left.

![CartPole Environment](docs/chapter7/img/p1.png)

The state space consists of 4 continuous variables:
- Cart position (-2.4 to 2.4)
- Cart velocity
- Pole angle (-15° to 15°)
- Pole angular velocity

The action space consists of 2 discrete actions:
- Push cart left (action=0)
- Push cart right (action=1)

The reward is +1 for each timestep the pole remains upright. The episode terminates when:
1. The pole angle exceeds ±15°
2. The cart position exceeds ±2.4 (edges of display)
3. The episode length reaches 200 steps

**Success criteria**: An optimal agent should achieve a reward of 200 per episode, meaning it can balance the pole for the maximum allowed timesteps.

```mermaid
graph TD
    subgraph "CartPole-v0 Environment"
        A["State (4-dim)"] --> B["Agent (DQN)"]
        B --> C["Action (0 or 1)"]
        C --> D["Environment"]
        D --> E["Reward (+1 per step)"]
        D --> F["Next State"]
        F --> B
    end
```

Sources: [docs/chapter7/project2.md:1-22], [docs/chapter7/img/p1.png]

## 2. DQN Implementation

For this project, a Double DQN implementation is recommended. The Double DQN algorithm helps reduce overestimation bias in Q-value estimates.

### 2.1 Network Architecture

The DQN model uses a simple Multi-Layer Perceptron (MLP) with fully connected layers:

```mermaid
graph LR
    A["Input Layer<br>(4 neurons)"] --> B["Hidden Layer<br>(128/256 neurons)"]
    B --> C["Output Layer<br>(2 neurons)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The network takes the state as input and outputs Q-values for each action. ReLU activation is used for hidden layers.

Sources: [notebooks/DoubleDQN.ipynb:25-40]

### 2.2 Core Components

The implementation consists of three main components:

```mermaid
flowchart TD
    A["DQN Agent"] --> B["Policy Network<br>(Updated every step)"]
    A --> C["Target Network<br>(Updated periodically)"]
    A --> D["Replay Buffer<br>(Stores transitions)"]
    
    B --> E["Select actions<br>using ε-greedy policy"]
    C --> F["Calculate target Q-values"]
    D --> G["Sample batches<br>for training"]
    
    G --> H["Update Policy Network"]
    H --> I["Periodically update<br>Target Network"]
```

#### Replay Buffer

The ReplayBuffer stores transitions (state, action, reward, next_state, done) and allows sampling random batches for training, which helps break correlations in sequential data.

```python
class ReplayBuffer:
    def __init__(self, capacity):
        self.buffer = deque(maxlen=capacity)
    
    def push(self, transition):
        self.buffer.append(transition)
        
    def sample(self, batch_size):
        return random.sample(self.buffer, batch_size)
```

Sources: [notebooks/DoubleDQN.ipynb:58-85]

#### Double DQN Algorithm

The key difference between standard DQN and Double DQN is how the target Q-value is calculated:

1. **Standard DQN**: Uses the target network to select and evaluate actions
   ```
   Q_target = reward + gamma * max(Q_target(next_state))
   ```

2. **Double DQN**: Uses the policy network to select actions and the target network to evaluate them
   ```
   next_action = argmax(Q_policy(next_state))
   Q_target = reward + gamma * Q_target(next_state, next_action)
   ```

This modification helps reduce the overestimation bias in Q-learning.

Sources: [notebooks/DoubleDQN.ipynb:102-187]

## 3. Training Process

The training process follows these steps:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant ReplayBuffer
    participant Networks
    
    loop For each episode
        Environment->>Agent: Reset environment
        loop For each step
            Agent->>Networks: Select action (ε-greedy)
            Agent->>Environment: Take action
            Environment->>Agent: Return next_state, reward, done
            Agent->>ReplayBuffer: Store transition
            
            alt If buffer has enough samples
                Agent->>ReplayBuffer: Sample batch
                Agent->>Networks: Update policy network
                
                alt Every target_update steps
                    Agent->>Networks: Update target network
                end
            end
            
            alt If done
                break Episode ended
                end
            end
        end
    end
```

### 3.1 Training Parameters

Typical hyperparameters for this task:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 0.0001 | Controls update step size |
| Gamma (discount factor) | 0.99 | Weight of future rewards |
| Epsilon start | 0.95 | Initial exploration rate |
| Epsilon end | 0.01 | Final exploration rate |
| Epsilon decay | 500 | Controls exploration schedule |
| Buffer size | 10000 | Replay buffer capacity |
| Batch size | 64 | Training batch size |
| Target update | 4 | Update frequency for target network |
| Hidden dimension | 128 or 256 | Size of hidden layer |

Sources: [notebooks/DoubleDQN.ipynb:306-328]

### 3.2 Training Loop

The training loop follows the standard reinforcement learning structure:

```python
for i_episode in range(num_episodes):
    state = env.reset()
    ep_reward = 0
    
    for t in range(max_steps):
        action = agent.select_action(state)
        next_state, reward, done, _ = env.step(action)
        agent.memory.push((state, action, reward, next_state, done))
        
        state = next_state
        ep_reward += reward
        agent.update()
        
        if done:
            break
            
    if i_episode % target_update == 0:
        agent.target_net.load_state_dict(agent.policy_net.state_dict())
```

Sources: [docs/chapter7/project2.md:23-53]

## 4. Evaluation

To evaluate the trained agent, we run it in the environment without the exploration mechanism (i.e., always selecting the action with highest Q-value).

```python
def test(agent, env, num_episodes):
    total_rewards = []
    
    for i_ep in range(num_episodes):
        state = env.reset()
        ep_reward = 0
        
        for t in range(max_steps):
            action = agent.predict_action(state)  # Greedy action selection
            next_state, reward, done, _ = env.step(action)
            state = next_state
            ep_reward += reward
            
            if done:
                break
                
        total_rewards.append(ep_reward)
        
    return total_rewards
```

Sources: [notebooks/DoubleDQN.ipynb:231-249]

## 5. Expected Results

A successful implementation should show:

1. **Increasing rewards** during training
2. **Episodes lasting longer** as training progresses
3. **Consistent performance** of around 200 reward in evaluation

Typical learning curves look like:

![Example learning curves](docs/chapter7/project2.md:59-71)

The moving average of rewards should increase and stabilize near 200, indicating the agent has learned to balance the pole for the maximum episode length.

Sources: [docs/chapter7/project2.md:56-71]

## 6. Common Challenges

1. **Instability in training** - DQN can be unstable; using techniques like Double DQN helps
2. **Hyperparameter tuning** - Exploration rate and its decay schedule are particularly important
3. **Overfitting** - The agent might perform well on similar scenarios but fail on slightly different ones

## 7. Extensions

Once you've implemented a working Double DQN, you might want to explore:

- **Dueling DQN** - Separates state value and action advantage estimation
- **Prioritized Experience Replay** - Samples more important transitions more frequently
- **Noisy Networks** - Adds parametric noise to weights for better exploration

These extensions are covered in later sections and other notebooks in the repository.

Sources: [notebooks/DuelingDQN.ipynb], [notebooks/PER_DQN.ipynb], [notebooks/NoisyDQN.ipynb]

---

# Page: Project 3: Pendulum

# Project 3: Pendulum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter12/chapter12.md](docs/chapter12/chapter12.md)
- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)

</details>



This document provides a comprehensive guide for implementing policy-based reinforcement learning methods to solve the Pendulum-v0 environment. Unlike the discrete action spaces covered in Projects 1 and 2, this project introduces continuous action spaces which require different approaches like DDPG (Deep Deterministic Policy Gradient). For discrete action space methods, see [Project 1: CliffWalking](#4.1) and [Project 2: CartPole](#4.2).

## Understanding the Pendulum-v0 Environment

The Pendulum-v0 is a classic control problem from OpenAI Gym where a pendulum starts at a random position, and the goal is to apply appropriate torque to swing it up so that it stays upright.

![image of Pendulum-v0 environment](img/image-20200820174814084.png)

Key characteristics of this environment:
- **State Space**: 3-dimensional continuous state representing the pendulum's angle and angular velocity
- **Action Space**: 1-dimensional continuous action space with values in range [-2, 2] representing the torque applied to the pendulum
- **Reward System**: Each step yields a reward between -16.27 (worst) and 0 (best)
- **Episode Termination**: Episodes don't terminate early; they run for a fixed number of timesteps

The environment can be initialized as follows:

```python
env = gym.make('Pendulum-v0') 
env.seed(1)  # Set environment random seed
n_states = env.observation_space.shape[0]  # Get total state dimensions
```

Sources: docs/chapter12/project3.md:1-17

## Policy-Based Methods for Continuous Control

For environments with continuous action spaces like Pendulum-v0, policy-based methods are more suitable than value-based methods like Q-learning. The key challenge is that the agent must output a specific continuous value rather than choosing from a discrete set of actions.

### Deep Deterministic Policy Gradient (DDPG)

DDPG is an actor-critic algorithm that excels at continuous control tasks. Let's examine its architecture:

```mermaid
flowchart TB
    subgraph "DDPG Architecture"
        Actor["Actor Network (Policy)"]
        Critic["Critic Network (Q-Value)"]
        TargetActor["Target Actor Network"]
        TargetCritic["Target Critic Network"]
        ReplayBuffer["Experience Replay Buffer"]
        
        Actor -->|"Outputs Action a=μ(s)"| Environment
        Environment -->|"State s, Reward r"| ReplayBuffer
        ReplayBuffer -->|"Sample (s,a,r,s')"| Critic
        ReplayBuffer -->|"Sample state s"| Actor
        
        Actor -->|"Soft Update"| TargetActor
        Critic -->|"Soft Update"| TargetCritic
        
        TargetActor -->|"Next Action a'=μ(s')"| TargetCritic
        TargetCritic -->|"Target Q-value"| Critic
    end
```

Key components of DDPG:

1. **Actor Network**: Directly maps states to actions (deterministic policy μθ(s))
2. **Critic Network**: Evaluates state-action pairs by estimating Q-values
3. **Target Networks**: Slowly updated copies of both networks for stability
4. **Experience Replay**: Stores transitions for batch learning and decorrelation
5. **Exploration Noise**: Added to actions during training for better exploration

Sources: docs/chapter12/chapter12.md:34-83

### Actor-Critic Architecture in DDPG

The actor-critic setup in DDPG works as follows:

```mermaid
flowchart LR
    subgraph "Actor-Critic Relationship"
        State["State s"] --> Actor["Actor (μθ)"]
        Actor -->|"Action a"| Environment["Environment"]
        Environment -->|"Next State s', Reward r"| Critic["Critic (Qw)"]
        State --> Critic
        Critic -->|"Gradient ∇θJ"| Actor
    end
```

- **Actor (Policy Network)**: Outputs a specific action value for a given state
- **Critic (Q Network)**: Evaluates the action by estimating its Q-value
- **Learning Process**:
  - The critic learns to estimate the true Q-value using TD learning
  - The actor is updated to maximize the Q-value estimated by the critic

Sources: docs/chapter12/chapter12.md:46-64

## Implementation Considerations

### Action Range Normalization

The Pendulum-v0 environment has an action range of [-2, 2], but neural networks with tanh activation functions output values in the range [-1, 1]. We need to normalize the actions:

```mermaid
flowchart LR
    subgraph "Action Normalization"
        NNOutput["Neural Network Output\n(tanh: [-1, 1])"] --> Scaling["Scaling Operation"]
        Scaling -->|"Scaled to [-2, 2]"| EnvironmentAction["Environment Action"]
    end
```

This can be implemented using a wrapper like `NormalizedActions` that scales the actions appropriately.

Sources: docs/chapter12/project3.md:76

### Exploration with Noise

To encourage exploration in continuous action spaces, we add noise to the actions during training:

```mermaid
flowchart TB
    subgraph "Exploration Strategy"
        State["State s"] --> PolicyNetwork["Policy Network"]
        PolicyNetwork -->|"Deterministic Action a"| AddNoise["Add Noise"]
        OUNoise["Ornstein-Uhlenbeck\nProcess"] -->|"Temporal Correlated\nNoise"| AddNoise
        AddNoise -->|"Exploration Action"| Environment["Environment"]
    end
```

The Ornstein-Uhlenbeck (OU) noise process is recommended for DDPG as it generates temporally correlated noise, which is beneficial for physical control problems where momentum plays a role.

Sources: docs/chapter12/project3.md:77, docs/chapter12/chapter12.md:86-88

## Implementation Structure

The project follows a standard reinforcement learning training loop:

```mermaid
flowchart TB
    subgraph "Training Loop"
        Init["Initialize Environment,\nAgent, and Memory"]
        Loop["For each episode"]
        Reset["Reset Environment"]
        Step["For each step in episode"]
        Action["Select Action + Noise"]
        Interact["Environment Interaction"]
        Store["Store Experience"]
        Update["Update Networks"]
        End["End Episode"]
        Plot["Plot Rewards"]
        
        Init --> Loop
        Loop --> Reset
        Reset --> Step
        Step --> Action
        Action --> Interact
        Interact -->|"State, Reward, Done"| Store
        Store --> Update
        Update --> Step
        Step -->|"If done"| End
        End --> Loop
        Loop -->|"After all episodes"| Plot
    end
```

The implementation needs to handle:
1. Environment setup
2. Agent implementation (DDPG)
3. Training loop
4. Evaluation
5. Visualization of results

Sources: docs/chapter12/project3.md:20-49

## Training and Evaluation

### Training Process

```python
rewards = []  # Record total rewards
moving_average_rewards = []  # Record moving average rewards
ep_steps = []
for i_episode in range(1, cfg.max_episodes+1):
    state = env.reset()  # Reset environment state
    ep_reward = 0
    for i_step in range(1, cfg.max_steps+1):
        action = agent.select_action(state)  # Select action based on current state
        next_state, reward, done, _ = env.step(action)  # Update environment
        ep_reward += reward
        agent.memory.push(state, action, reward, next_state, done)  # Store transition
        state = next_state  # Move to next state
        agent.update()  # Update networks at each step
        if done:
            break
    # Update target network periodically
    if i_episode % cfg.target_update == 0:
        agent.target_net.load_state_dict(agent.policy_net.state_dict())
    # Record and process rewards
    rewards.append(ep_reward)
    # Calculate moving average reward
    if i_episode == 1:
        moving_average_rewards.append(ep_reward)
    else:
        moving_average_rewards.append(0.9*moving_average_rewards[-1]+0.1*ep_reward)
```

Sources: docs/chapter12/project3.md:20-49

### Expected Results

After successful training, the agent should be able to learn a policy that keeps the pendulum upright, resulting in rewards that improve over time. The project requires visualizing:

1. Raw rewards over episodes
2. Moving average rewards over episodes
3. Steps per episode

Typical visualization results should show a trend of increasing rewards:

![rewards_train](assets/rewards_train.png)
![moving_average_rewards_train](assets/moving_average_rewards_train.png)

Sources: docs/chapter12/project3.md:54-72

## Advanced Techniques and Extensions

While DDPG is effective for solving the Pendulum-v0 environment, several improvements and variations can enhance performance:

### Twin Delayed DDPG (TD3)

TD3 addresses DDPG's tendency to overestimate Q-values through three key modifications:

1. **Clipped Double Q-learning**: Uses two Q-functions and takes the minimum value
2. **Delayed Policy Updates**: Updates the policy less frequently than the Q-function
3. **Target Policy Smoothing**: Adds noise to the target action to create a smoothing effect

```mermaid
flowchart TB
    subgraph "TD3 Improvements Over DDPG"
        DoubleQ["Clipped Double Q-learning"]
        Delayed["Delayed Policy Updates"]
        Smoothing["Target Policy Smoothing"]
        
        DDPG["Basic DDPG"] --> DoubleQ
        DoubleQ --> Delayed
        Delayed --> Smoothing
        Smoothing --> TD3["TD3: More Stable Learning"]
    end
```

Sources: docs/chapter12/chapter12.md:89-129

## Conclusion

Project 3: Pendulum introduces continuous control using policy-based methods, specifically DDPG. The project requires implementing an agent that can learn to balance the pendulum in an upright position by outputting continuous torque values. 

The key challenges include:
1. Handling continuous action spaces
2. Implementing the actor-critic architecture
3. Normalizing actions between network output and environment input
4. Adding appropriate noise for exploration
5. Analyzing learning performance through rewards visualization

This project serves as a foundation for understanding more complex continuous control tasks in reinforcement learning.

Sources: docs/chapter12/project3.md, docs/chapter12/chapter12.md

---

# Page: Notebook Implementations

# Notebook Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [notebooks/A2C.ipynb](notebooks/A2C.ipynb)
- [notebooks/DDPG.ipynb](notebooks/DDPG.ipynb)
- [notebooks/DQN.ipynb](notebooks/DQN.ipynb)
- [notebooks/DoubleDQN.ipynb](notebooks/DoubleDQN.ipynb)
- [notebooks/DuelingDQN.ipynb](notebooks/DuelingDQN.ipynb)
- [notebooks/MonteCarlo.ipynb](notebooks/MonteCarlo.ipynb)
- [notebooks/NoisyDQN.ipynb](notebooks/NoisyDQN.ipynb)
- [notebooks/PER_DQN.ipynb](notebooks/PER_DQN.ipynb)
- [notebooks/PPO.ipynb](notebooks/PPO.ipynb)
- [notebooks/PolicyGradient.ipynb](notebooks/PolicyGradient.ipynb)
- [notebooks/common/multiprocessing_env.py](notebooks/common/multiprocessing_env.py)

</details>



## Purpose and Scope

This page documents the Jupyter notebook implementations of reinforcement learning algorithms in the EasyRL repository. These notebooks provide working examples of various RL algorithms with detailed explanations, allowing users to understand both the theoretical concepts and practical implementation details. Each notebook contains a complete, self-contained implementation that can be run independently.

For implementation of projects that apply these algorithms to specific environments, see [Project Implementations](#4.1).

## Overview of Notebook Structure

The notebooks follow a consistent structure to make learning and comparison between algorithms easier:

```mermaid
flowchart TB
    subgraph "Notebook Structure"
        A["Algorithm Definition"] --> B["Model Definition"]
        A --> C["Experience Replay Definition"]
        A --> D["Core Algorithm Implementation"]
        E["Training Definition"] --> F["Training Loop"]
        E --> G["Testing Loop"]
        H["Environment Setup"] --> I["Environment Configuration"]
        H --> J["Agent Configuration"]
        K["Parameter Configuration"] --> L["Hyperparameters"]
        K --> M["Visualization Functions"]
        N["Experiment Execution"] --> O["Training Execution"]
        N --> P["Testing Execution"]
        N --> Q["Results Visualization"]
    end
```

Sources: [notebooks/DoubleDQN.ipynb:1-96](), [notebooks/DQN.ipynb:1-22]()

### Common Components

Each notebook typically includes these key sections:

1. **Algorithm Definition**: Explanation of the algorithm with mathematical formulation
2. **Model Definition**: Neural network architecture implementation
3. **Experience Replay**: Buffer implementation for storing and sampling transitions
4. **Core Algorithm**: Implementation of the main algorithm logic
5. **Training and Testing**: Functions for training and evaluating the model
6. **Environment Setup**: Configuration of the environment and agent
7. **Parameter Configuration**: Hyperparameter settings
8. **Experiment Execution**: Running training and testing procedures

## Algorithm Implementations

The repository provides implementations of various reinforcement learning algorithms spanning different categories:

```mermaid
flowchart TD
    A["Reinforcement Learning Algorithms"] --> B["Value-Based Methods"]
    A --> C["Policy-Based Methods"]
    A --> D["Actor-Critic Methods"]
    
    B --> E["Basic Methods"]
    B --> F["Advanced DQN Variants"]
    
    E --> G["DQN"]
    E --> H["Monte Carlo"]
    
    F --> I["Double DQN"]
    F --> J["Dueling DQN"]
    F --> K["Prioritized Experience DQN"]
    F --> L["Noisy DQN"]
    
    C --> M["Policy Gradient"]
    
    D --> N["A2C"]
    D --> O["DDPG"]
    
    classDef notebook fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class G,H,I,J,K,L,M,N,O notebook;
```

Sources: [notebooks/DQN.ipynb](), [notebooks/DoubleDQN.ipynb](), [notebooks/DuelingDQN.ipynb](), [notebooks/PER_DQN.ipynb](), [notebooks/NoisyDQN.ipynb](), [notebooks/MonteCarlo.ipynb](), [notebooks/PolicyGradient.ipynb](), [notebooks/A2C.ipynb](), [notebooks/DDPG.ipynb]()

## Implementation Details

### Core Classes and Components

Most algorithm implementations share similar components, though the specific implementation details vary:

```mermaid
classDiagram
    class "NeuralNetwork" {
        +forward(state)
    }
    
    class "ReplayBuffer" {
        +push(transition)
        +sample(batch_size)
        +clear()
        +__len__()
    }
    
    class "Agent" {
        +sample_action(state)
        +predict_action(state)
        +update()
    }
    
    class "TrainingFunctions" {
        +train(cfg, env, agent)
        +test(cfg, env, agent)
    }
    
    class "EnvironmentSetup" {
        +env_agent_config(cfg)
    }
    
    class "ParameterConfig" {
        +hyperparameters
        +seed
        +visualization_functions
    }
    
    "Agent" --> "NeuralNetwork" : uses
    "Agent" --> "ReplayBuffer" : uses
    "TrainingFunctions" --> "Agent" : uses
    "TrainingFunctions" --> "EnvironmentSetup" : uses
    "EnvironmentSetup" --> "Agent" : creates
    "EnvironmentSetup" --> "NeuralNetwork" : creates
```

Sources: [notebooks/DQN.ipynb:25-46](), [notebooks/DQN.ipynb:58-91](), [notebooks/DQN.ipynb:128-207]()

### Model Definitions

Different algorithms use various neural network architectures. Here's an overview of the common models:

| Algorithm | Model Type | Key Features |
|-----------|------------|--------------|
| DQN | MLP | Basic 3-layer network for Q-value estimation |
| DoubleDQN | MLP | Same as DQN, with different update rule |
| DuelingDQN | DuelingNet | Separate value and advantage streams |
| NoisyDQN | NoisyMLP | Added noise parameters to weights |
| A2C | ActorCritic | Separate actor and critic networks |
| DDPG | Actor/Critic | Separate networks for deterministic policy and Q-value |
| PolicyGradient | PGNet | Network with sigmoid output for policy |

Sources: [notebooks/DQN.ipynb:25-46](), [notebooks/DuelingDQN.ipynb:30-66](), [notebooks/A2C.ipynb:33-55](), [notebooks/DDPG.ipynb:28-61]()

### Experience Replay

Most deep RL algorithms use some form of experience replay to store and sample transitions. The basic implementation is:

```mermaid
classDiagram
    class "ReplayBuffer" {
        -buffer : deque
        -capacity : int
        +push(transition)
        +sample(batch_size, sequential)
        +clear()
        +__len__()
    }
    
    class "PrioritizedReplayBuffer" {
        -tree : SumTree
        -alpha : float
        -beta : float
        -epsilon : float
        +push(error, sample)
        +sample(batch_size)
        +batch_update(indices, errors)
    }
    
    "PrioritizedReplayBuffer" --|> "ReplayBuffer" : extends
```

Sources: [notebooks/DQN.ipynb:58-91](), [notebooks/PER_DQN.ipynb:65-204]()

### Algorithm Update Methods

At the core of each algorithm is the update method that implements the learning process. Here's a comparison of update methods for different algorithms:

| Algorithm | Key Update Features |
|-----------|---------------------|
| DQN | Q-learning with fixed target network |
| DoubleDQN | Uses current network for action selection, target network for value estimation |
| DuelingDQN | Advantage function decomposition |
| PER_DQN | Prioritized sampling based on TD error |
| NoisyDQN | Stochastic network parameters |
| PolicyGradient | Direct policy optimization with REINFORCE |
| A2C | Actor-critic with advantage estimation |
| DDPG | Deterministic policy gradient with soft target updates |

Sources: [notebooks/DQN.ipynb:184-207](), [notebooks/DoubleDQN.ipynb:155-187](), [notebooks/PER_DQN.ipynb:270-308](), [notebooks/A2C.ipynb:73-79]()

## Training and Testing Framework

Each notebook includes standardized functions for training and testing the algorithms:

```mermaid
flowchart TD
    A["train(cfg, env, agent)"] --> B["Initialize metrics"]
    B --> C["Loop over episodes"]
    C --> D["Reset environment"]
    D --> E["Loop over steps"]
    E --> F["Sample action"]
    F --> G["Take step in environment"]
    G --> H["Store transition"]
    H --> I["Update agent"]
    I --> J{{"Done?"}}
    J -- "Yes" --> K["Record metrics"]
    J -- "No" --> E
    K --> L{{"More episodes?"}}
    L -- "Yes" --> C
    L -- "No" --> M["Return results"]
    
    N["test(cfg, env, agent)"] --> O["Initialize metrics"]
    O --> P["Loop over episodes"]
    P --> Q["Reset environment"]
    Q --> R["Loop over steps"]
    R --> S["Predict action"]
    S --> T["Take step in environment"]
    T --> U{{"Done?"}}
    U -- "Yes" --> V["Record metrics"]
    U -- "No" --> R
    V --> W{{"More episodes?"}}
    W -- "Yes" --> P
    W -- "No" --> X["Return results"]
```

Sources: [notebooks/DQN.ipynb:223-273](), [notebooks/DoubleDQN.ipynb:223-273]()

## Environment Setup

The environment setup is standardized across notebooks:

```mermaid
flowchart LR
    A["env_agent_config(cfg)"] --> B["Create environment"]
    B --> C["Set random seed"]
    C --> D["Get state/action dimensions"]
    D --> E["Update config with dimensions"]
    E --> F["Create model"]
    F --> G["Create memory buffer"]
    G --> H["Create agent"]
    H --> I["Return environment and agent"]
```

Sources: [notebooks/DQN.ipynb:290-316](), [notebooks/DoubleDQN.ipynb:290-316]()

## Hyperparameter Configuration

Each algorithm has its own set of hyperparameters, but many are common across algorithms:

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| algo_name | Algorithm name | DQN, DoubleDQN, etc. |
| env_name | Environment name | CartPole-v0, CartPole-v1 |
| train_eps | Number of training episodes | 100-200 |
| test_eps | Number of testing episodes | 10-20 |
| max_steps | Maximum steps per episode | 100000 |
| gamma | Discount factor | 0.95-0.99 |
| epsilon_start | Initial exploration rate | 0.95 |
| epsilon_end | Final exploration rate | 0.01 |
| epsilon_decay | Decay rate for exploration | 500 |
| lr | Learning rate | 0.0001 |
| memory_capacity | Replay buffer capacity | 10000-100000 |
| batch_size | Training batch size | 64 |
| target_update | Target network update frequency | 4 |
| hidden_dim | Hidden layer size | 128-256 |
| device | Computing device | cpu, cuda |
| seed | Random seed | various |

Sources: [notebooks/DQN.ipynb:332-366](), [notebooks/DoubleDQN.ipynb:306-349]()

## Multi-Processing Support

For algorithms that can benefit from parallel environment execution, the repository includes support for vectorized environments:

```mermaid
classDiagram
    class "VecEnv" {
        <<abstract>>
        +reset()
        +step_async(actions)
        +step_wait()
        +close()
        +step(actions)
    }
    
    class "SubprocVecEnv" {
        -remotes : List
        -work_remotes : List
        -ps : List[Process]
        +step_async(actions)
        +step_wait()
        +reset()
        +reset_task()
        +close()
    }
    
    class "CloudpickleWrapper" {
        -x : Any
        +__getstate__()
        +__setstate__(ob)
    }
    
    VecEnv <|-- SubprocVecEnv : implements
    SubprocVecEnv --> CloudpickleWrapper : uses
```

Sources: [notebooks/common/multiprocessing_env.py:31-153]()

## Running Experiments

Each notebook ends with experiment execution code that:

1. Initializes configuration parameters
2. Sets up the environment and agent
3. Runs training
4. Runs testing
5. Visualizes the results (typically using matplotlib and seaborn)

Sources: [notebooks/DQN.ipynb:368-416](), [notebooks/DoubleDQN.ipynb:373-446]()

## Conclusion

The notebook implementations provide a comprehensive set of reinforcement learning algorithms with a consistent structure. Each notebook can be run independently to understand and experiment with different RL approaches. The code is well-commented and organized to facilitate learning and extension.

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/chapter14/chapter14.md](docs/chapter14/chapter14.md)
- [docs/index.html](docs/index.html)
- [docs/res/qrcode_dangdang.png](docs/res/qrcode_dangdang.png)
- [docs/res/qrcode_jingdong.jpg](docs/res/qrcode_jingdong.jpg)
- [docs/res/qrcode_jingdong.png](docs/res/qrcode_jingdong.png)
- [papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md](papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md)
- [papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md](papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md)
- [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md](papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md)
- [papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md](papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md)
- [papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md](papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md)
- [papers/Policy_gradient/Proximal Policy Optimization Algorithms.md](papers/Policy_gradient/Proximal Policy Optimization Algorithms.md)
- [papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md](papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md)
- [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md](papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md)
- [papers/Policy_gradient/Trust Region Policy Optimization.md](papers/Policy_gradient/Trust Region Policy Optimization.md)

</details>



This page provides an overview of the various additional materials and resources available in the EasyRL repository beyond the core instructional content. These resources include research paper interpretations, algorithm implementations, external references, and purchasing options for the physical book. For information about specific reinforcement learning algorithms, see the respective chapter pages in the main documentation.

## Resource Types Overview

The EasyRL repository offers a variety of supplementary resources designed to enhance the learning experience:

```mermaid
graph TD
    Resources["EasyRL Resources"] --> Documentation["Documentation Resources"]
    Resources --> Implementation["Implementation Resources"]
    Resources --> External["External Resources"]
    Resources --> Papers["Research Papers"]
    
    Documentation --> PDFDownloads["PDF Downloads"]
    Documentation --> Errata["Errata & Updates"]
    
    Implementation --> Notebooks["Jupyter Notebooks"]
    Implementation --> JoyRL["JoyRL Framework"]
    
    External --> PurchaseLinks["Book Purchase Links"]
    External --> RelatedRepos["Related Repositories"]
    External --> Videos["Tutorial Videos"]
    
    Papers --> PolicyGradient["Policy Gradient Papers"]
    Papers --> VisualRL["Visual RL Papers"]
```

Sources: [docs/README.md:45-56](), [docs/README.md:89-95]()

## PDF Downloads

The complete textbook is available as a downloadable PDF in different versions:

| Version | Description | Link |
|---------|-------------|------|
| Standard | Complete book with high-resolution images | GitHub Releases or Baidu Cloud Disk (access code: us6a) |
| Compressed | Smaller file size with lower image resolution | Baidu Cloud Disk (access code: tzds) |

The PDF version is the initial draft of the book, while the physical version published by Posts & Telecom Press has undergone additional professional editing.

Sources: [docs/README.md:48-54]()

## Research Paper Interpretations

The repository includes interpretations and explanations of key research papers in reinforcement learning, organized by algorithm type:

```mermaid
graph TD
    Papers["Research Papers"] --> PG["Policy Gradient Papers"]
    Papers --> DQN["DQN Papers"]
    Papers --> AC["Actor-Critic Papers"]
    Papers --> Visual["Visual RL Papers"]
    
    PG --> PPO["PPO - Proximal Policy Optimization"]
    PG --> TRPO["TRPO - Trust Region Policy Optimization"]
    PG --> A3C["A3C - Asynchronous Advantage Actor-Critic"]
    
    AC --> SAC["SAC - Soft Actor-Critic"]
    AC --> DDPG["DDPG - Deep Deterministic Policy Gradient"]
    AC --> TD3["TD3 - Twin Delayed DDPG"]
    
    Visual --> VRLList["Awesome Visual RL Paper List"]
```

The paper summaries provide:
- Author information and institution
- Key contributions
- Algorithm explanations
- Experimental results
- Critical analysis

To access the paper interpretations, visit the `papers` directory in the repository.

Sources: [docs/README.md:88-90](), [docs/chapter14/chapter14.md:1](), [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md:1-158](), [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md:1-151]()

## Code Implementations

The repository contains two main sources of code implementations:

1. **Book Companion Code**: Located in the `notebooks` directory, these implementations correspond directly to algorithms discussed in the book.
2. **JoyRL Framework**: An independently maintained reinforcement learning framework with both offline and online versions.

The implementations cover a wide range of algorithms:

| Algorithm Category | Implementations |
|--------------------|-----------------|
| Tabular Methods | Value Iteration, Q-learning, Sarsa, Monte Carlo |
| Policy Gradient | Basic Policy Gradient, PPO |
| Value-Based | DQN, Double DQN, Dueling DQN, Prioritized Experience Replay DQN, Noisy DQN |
| Actor-Critic | A2C, DDPG |

Sources: [docs/README.md:80-86](), [docs/README.md:61-79]()

## Algorithm Implementation Map

The following diagram maps reinforcement learning concepts to their code implementations in the repository:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"] --> Tabular["Tabular Methods"]
    RL --> PG["Policy Gradient Methods"]
    RL --> DQN["Deep Q-Networks"]
    RL --> AC["Actor-Critic Methods"]
    
    Tabular --> ValueIter["Value Iteration"]
    Tabular --> QLearning["Q-Learning"]
    Tabular --> Sarsa["SARSA"]
    Tabular --> MC["Monte Carlo"]
    
    PG --> BasicPG["Basic Policy Gradient"]
    PG --> PPO["Proximal Policy Optimization"]
    
    DQN --> BasicDQN["Basic DQN"]
    DQN --> DoubleDQN["Double DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    DQN --> PERDQN["Prioritized Experience Replay"]
    DQN --> NoisyDQN["Noisy DQN"]
    
    AC --> A2C["Advantage Actor-Critic"]
    AC --> DDPG["Deep Deterministic Policy Gradient"]
    
    ValueIter --> ValueIterCode["notebooks/Value Iteration/value_iteration.ipynb"]
    QLearning --> QLearningCode["notebooks/Q-learning"]
    Sarsa --> SarsaCode["notebooks/Sarsa.ipynb"]
    MC --> MCCode["notebooks/MonteCarlo.ipynb"]
    
    BasicPG --> PGCode["notebooks/PolicyGradient.ipynb"]
    PPO --> PPOCode["notebooks/PPO.ipynb"]
    
    BasicDQN --> DQNCode["notebooks/DQN.ipynb"]
    DoubleDQN --> DoubleDQNCode["notebooks/DoubleDQN.ipynb"]
    DuelingDQN --> DuelingDQNCode["notebooks/DuelingDQN.ipynb"]
    PERDQN --> PERDQNCode["notebooks/PER_DQN.ipynb"]
    NoisyDQN --> NoisyDQNCode["notebooks/NoisyDQN.ipynb"]
    
    A2C --> A2CCode["notebooks/A2C.ipynb"]
    DDPG --> DDPGCode["notebooks/DDPG.ipynb"]
```

Sources: [docs/README.md:63-78]()

## Project Implementations

The repository includes three practical project implementations that demonstrate the application of reinforcement learning algorithms to specific problems:

1. **Project 1: CliffWalking using Q-learning**
   - Demonstrates the application of Q-learning to solve a grid-world navigation problem

2. **Project 2: CartPole using DQN**
   - Shows how to implement DQN to balance a pole on a cart

3. **Project 3: Pendulum using Policy-Based Methods**
   - Illustrates the use of policy-based methods for continuous control of a pendulum

Sources: [docs/README.md:63-78](), [docs/_sidebar.md:8](), [docs/_sidebar.md:17](), [docs/_sidebar.md:28]()

## External Resources

### Book Purchase Options

The physical book "Easy RL: Reinforcement Learning Tutorial" (Chinese title: "蘑菇书EasyRL") is available for purchase through:

1. **JD (京东)**: [https://item.jd.com/13075567.html](https://item.jd.com/13075567.html)
2. **Dangdang (当当)**: [http://product.dangdang.com/29374163.html](http://product.dangdang.com/29374163.html)

QR codes for these purchase options are included in the repository.

### Related Repositories

Additional resources that complement EasyRL:

1. **LS-Imagine**: For reinforcement learning in Minecraft
   - Repository: [https://github.com/qiwang067/LS-Imagine](https://github.com/qiwang067/LS-Imagine)

2. **Awesome Visual RL**: Curated list of papers on visual reinforcement learning
   - Repository: [https://github.com/qiwang067/awesome-visual-rl](https://github.com/qiwang067/awesome-visual-rl)

3. **LeeDL-Tutorial**: Tutorial on deep learning based on Lee Hongyi's course
   - Repository: [https://github.com/datawhalechina/leedl-tutorial](https://github.com/datawhalechina/leedl-tutorial)

### Video Tutorials

Several video tutorials related to EasyRL are available on Bilibili:
1. "EasyRL Reinforcement Learning Tutorial Publication"
2. "Origin of Mushroom Book and RL Beginner's Guide"
3. "EasyRL Open Source Team Learning Activities"
4. "EasyRL Open Source Learning and Growth"

Sources: [docs/README.md:19-41](), [docs/README.md:92-96](), [docs/README.md:98-102]()

## Community and Contributions

You can join the EasyRL reader community by scanning the QR code in the repository and replying with the keyword "Easy-RL Reader Exchange Group" to the Datawhale public account.

For citation purposes, please use the following format:

```
Qi Wang, Yiyuan Yang, Ji Jiang，Easy RL: Reinforcement Learning Tutorial，Posts & Telecom Press，https://github.com/datawhalechina/easy-rl, 2022.
```

Sources: [docs/README.md:169-171](), [docs/README.md:128-156]()

## Additional Resources

- **Book rating on Douban**: [https://book.douban.com/subject/35781275/](https://book.douban.com/subject/35781275/)
- **Errata and updates**: [https://datawhalechina.github.io/easy-rl/#/errata](https://datawhalechina.github.io/easy-rl/#/errata)
- **Online reading**: [https://datawhalechina.github.io/easy-rl/](https://datawhalechina.github.io/easy-rl/)

Sources: [docs/README.md:40-46]()

---

# Page: Research Papers

# Research Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md](papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md)
- [papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md](papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md)
- [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md](papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md)
- [papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md](papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md)
- [papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md](papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md)
- [papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md](papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md)
- [papers/Policy_gradient/PDF/A Distributional Perspective on Reinforcement Learning.pdf](papers/Policy_gradient/PDF/A Distributional Perspective on Reinforcement Learning.pdf)
- [papers/Policy_gradient/PDF/High-Dimensional Continuous Control Using Generalised Advantage Estimation.pdf](papers/Policy_gradient/PDF/High-Dimensional Continuous Control Using Generalised Advantage Estimation.pdf)
- [papers/Policy_gradient/PDF/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.pdf](papers/Policy_gradient/PDF/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.pdf)
- [papers/Policy_gradient/Proximal Policy Optimization Algorithms.md](papers/Policy_gradient/Proximal Policy Optimization Algorithms.md)
- [papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md](papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md)
- [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md](papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md)
- [papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md](papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md)
- [papers/Policy_gradient/Trust Region Policy Optimization.md](papers/Policy_gradient/Trust Region Policy Optimization.md)

</details>



## Purpose and Scope

This page provides an overview of key research papers that form the theoretical foundation for the reinforcement learning algorithms implemented in the easy-rl repository. These papers represent important contributions to policy gradient methods, actor-critic methods, and other reinforcement learning approaches that are either directly implemented or referenced in the codebase.

For information about specific algorithm implementations, see [Practical Implementations](#4).

## Research Paper Taxonomy

The research papers in reinforcement learning can be organized into several categories based on their methodological approaches. The following diagram illustrates the taxonomy of papers covered in this repository:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"]
    PG["Policy Gradient Methods"]
    AC["Actor-Critic Methods"]
    TF["Theoretical Frameworks"]
    
    RL --> PG
    RL --> AC
    RL --> TF
    
    PG --> PPO["PPO: Proximal Policy Optimization"]
    PG --> TRPO["TRPO: Trust Region Policy Optimization"]
    PG --> ACKTR["ACKTR: Actor-Critic with Kronecker-Factored Trust Region"]
    PG --> DPG["DPG: Deterministic Policy Gradient"]
    
    AC --> SAC["SAC: Soft Actor-Critic"]
    AC --> A3C["A3C: Asynchronous Advantage Actor-Critic"]
    AC --> TD3["TD3: Twin Delayed DDPG"]
    
    TF --> AB["Action-Dependent Baselines"]
    TF --> BGVP["Bridging Value & Policy Learning"]
    TF --> DIST["Distributional RL"]
```

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation.md, papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md, papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md, papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md, papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md, papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md, papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md

## Algorithm Reference Map

The following diagram shows how the research papers map to implementations in the codebase:

```mermaid
graph LR
    PAPERS["Research Papers"] --> IMPL["Algorithm Implementations"]
    
    subgraph "Policy Gradient Papers"
        PPO_P["PPO (Schulman et al., 2017)"]
        TRPO_P["TRPO (Schulman et al., 2015)"]
        ACKTR_P["ACKTR (Wu et al., 2017)"]
        DPG_P["DPG (Silver et al., 2014)"]
    end
    
    subgraph "Actor-Critic Papers"
        SAC_P["SAC (Haarnoja et al., 2018)"]
        A3C_P["A3C (Mnih et al., 2016)"]
        TD3_P["TD3 (Fujimoto et al., 2018)"]
    end
    
    subgraph "Implementations"
        PPO_I["PolicyGradient.PPO"]
        TRPO_I["PolicyGradient.TRPO"]
        ACKTR_I["PolicyGradient.ACKTR"]
        DPG_I["PolicyGradient.DPG"]
        SAC_I["AC.SAC"]
        A3C_I["AC.A3C"]
        TD3_I["AC.TD3"]
    end
    
    PPO_P --> PPO_I
    TRPO_P --> TRPO_I
    ACKTR_P --> ACKTR_I
    DPG_P --> DPG_I
    SAC_P --> SAC_I
    A3C_P --> A3C_I
    TD3_P --> TD3_I
```

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation.md, papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md, papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md, papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

## Policy Gradient Methods

Policy gradient methods directly optimize the policy by updating its parameters in the direction of the gradient of the expected return.

### Proximal Policy Optimization (PPO)

**Paper**: "Proximal Policy Optimization Algorithms" by John Schulman et al. (2017)

PPO represents a family of policy optimization methods that use multiple epochs of stochastic gradient ascent to perform each policy update. It offers the stability and reliability of trust region methods while being much simpler to implement, applicable to more general settings, and having better overall performance.

Key contributions:
- Introduction of a clipped surrogate objective to constrain policy updates:
  ```
  L^CLIP(θ) = E[min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t)]
  ```
- Development of an adaptive KL penalty variant (PPO-pen)
- Combination with value function estimation and entropy bonus

PPO has become widely used due to its simplicity and effectiveness across various domains.

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md

### Trust Region Policy Optimization (TRPO)

**Paper**: "Trust Region Policy Optimization" by John Schulman et al. (2015)

TRPO is a policy optimization method that guarantees monotonic improvement through constrained optimization. It addresses the challenge of determining appropriate step sizes in policy gradient methods.

Key contributions:
- Theoretical proof of monotonic policy improvement guarantees
- Practical algorithm using KL-divergence constraint for policy updates:
  ```
  maximize_θ E[π_θ(a|s)/π_θ_old(a|s) * A_π_θ_old(s,a)]
  subject to E[KL[π_θ_old(·|s), π_θ(·|s)]] ≤ δ
  ```
- Introduction of both "single path" and "vine" sampling procedures
- Effective solution using conjugate gradient and Fisher information matrix

While more complex than PPO, TRPO provides stronger theoretical guarantees.

Sources: papers/Policy_gradient/Trust Region Policy Optimization.md

### Actor-Critic with Kronecker-Factored Trust Region (ACKTR)

**Paper**: "Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation" by Yuhuai Wu et al. (2017)

ACKTR extends the natural policy gradient framework by applying Kronecker-factored approximations to both the actor and critic in actor-critic methods.

Key contributions:
- First scalable trust region natural gradient method for actor-critic
- Efficient approximation of the Fisher information matrix using K-FAC
- Extension of natural policy gradients to optimize the value function via Gauss-Newton approximation
- Trust region optimization for robust step size selection

ACKTR achieves higher rewards with 2-3x better sample efficiency compared to prior actor-critic methods.

Sources: papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation.md

### Deterministic Policy Gradient (DPG)

**Paper**: "Deterministic Policy Gradient Algorithms" by David Silver et al. (2014)

DPG extends traditional stochastic policy gradient methods by developing a framework for deterministic policies, which are more sample-efficient for problems with continuous action spaces.

Key contributions:
- Theoretical derivation of the deterministic policy gradient:
  ```
  ∇_θJ(μ_θ) = E_s[∇_θμ_θ(s)∇_aQ^μ(s,a)|a=μ_θ(s)]
  ```
- Compatibility with off-policy learning through behavior policies
- Development of both on-policy and off-policy actor-critic algorithms based on DPG

DPG forms the theoretical foundation for algorithms like DDPG and TD3.

Sources: papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md

## Actor-Critic Methods

Actor-critic methods combine policy-based (actor) and value-based (critic) learning approaches, where the critic evaluates the actor's policy and helps reduce variance in policy updates.

### Soft Actor-Critic (SAC)

**Paper**: "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor" by Tuomas Haarnoja et al. (2018)

SAC is an off-policy actor-critic method based on the maximum entropy reinforcement learning framework, which optimizes both expected return and entropy.

Key contributions:
- Integration of entropy maximization for robustness and exploration:
  ```
  J(π) = E_π[∑_t r(s_t,a_t) + α·H(π(·|s_t))]
  ```
- Development of "soft" policy iteration that incorporates entropy into Q-function and policy updates
- Practical algorithm using two Q-networks to mitigate overestimation bias
- Automatic temperature parameter adjustment

SAC has demonstrated exceptional performance in continuous control tasks, particularly in robotics applications.

Sources: papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md

### Asynchronous Advantage Actor-Critic (A3C)

**Paper**: "Asynchronous Methods for Deep Reinforcement Learning" by Volodymyr Mnih et al. (2016)

A3C is a groundbreaking algorithm that introduced an asynchronous, parallel training framework to stabilize deep reinforcement learning without using experience replay.

Key contributions:
- Asynchronous parallel training with multiple workers updating a shared model
- Effective use of n-step returns for advantage estimation
- Elimination of the need for experience replay through decorrelation via parallel sampling
- Application to both discrete and continuous control problems

A3C significantly improved the training speed and stability of deep RL methods, making it highly influential in the field.

Sources: papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md

### Twin Delayed DDPG (TD3)

**Paper**: "Addressing Function Approximation Error in Actor-Critic Methods" by Scott Fujimoto et al. (2018)

TD3 addresses function approximation errors in actor-critic methods, specifically the overestimation bias problem that affects algorithms like DDPG.

Key contributions:
- Clipped double Q-learning to reduce overestimation bias:
  ```
  y = r + γ·min(Q_θ1'(s',a'), Q_θ2'(s',a'))
  ```
- Target policy smoothing regularization through noisy actions
- Delayed policy updates to reduce variance

TD3 achieves significant performance improvements over DDPG across multiple continuous control benchmarks.

Sources: papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

## Theoretical Advances

These papers provide important theoretical insights that inform the development of reinforcement learning algorithms.

### Action-Dependent Baselines

**Paper**: "The Mirage of Action-Dependent Baselines in Reinforcement Learning" by George Tucker et al.

This paper critically examines previous work on action-dependent baselines for variance reduction in policy gradient methods, showing that many claimed improvements were due to implementation details rather than theoretical advances.

Key contributions:
- Variance decomposition analysis of policy gradient estimators
- Clarification that action-dependent baselines must maintain unbiasedness
- Introduction of the "horizon-aware value function" for improved performance

Sources: papers/Policy_gradient/The Mirage of Action-Dependent Baselines in Reinforcement Learning.md

### Bridging Value and Policy Learning

**Paper**: "Bridging the Gap Between Value and Policy Based Reinforcement Learning" by Ofir Nachum et al.

This paper connects value-based and policy-based reinforcement learning through entropy regularization, proposing a stable off-policy algorithm called Path Consistency Learning (PCL).

Key contributions:
- Theoretical connection between entropy-regularized policy gradients and soft Q-learning
- Path consistency learning condition for off-policy training
- Multi-step consistency for improved stability and performance

Sources: papers/Policy_gradient/Bridging the Gap Between Value and Policy Based Reinforcement Learning.md

### Distributional Reinforcement Learning

**Paper**: "A Distributional Perspective on Reinforcement Learning" by Marc G. Bellemare et al.

This paper introduces a distributional approach to reinforcement learning, modeling the entire distribution of returns rather than just the expected value.

Key contributions:
- Distributional Bellman equation for modeling return distributions
- Categorical DQN (C51) algorithm with parameterized distribution
- Demonstration of improved performance through distributional modeling

Sources: papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md

## Comparative Analysis

The following table summarizes key characteristics of the major algorithms covered:

| Algorithm | Year | Type | Policy Type | On/Off-Policy | Key Innovation |
|-----------|------|------|-------------|---------------|----------------|
| DPG       | 2014 | Policy Gradient | Deterministic | Off-policy | Deterministic policy framework |
| TRPO      | 2015 | Policy Gradient | Stochastic | On-policy | Trust region constraint |
| A3C       | 2016 | Actor-Critic | Stochastic | On-policy | Asynchronous parallel training |
| ACKTR     | 2017 | Actor-Critic | Stochastic | On-policy | Kronecker-factored natural gradients |
| PPO       | 2017 | Policy Gradient | Stochastic | On-policy | Clipped surrogate objective |
| SAC       | 2018 | Actor-Critic | Stochastic | Off-policy | Maximum entropy framework |
| TD3       | 2018 | Actor-Critic | Deterministic | Off-policy | Twin Q-networks with regularization |

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation.md, papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md, papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md, papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

## Algorithm Evolution

The following diagram illustrates the chronological development and influence relationships between key algorithms:

```mermaid
graph TB
    PG["Policy Gradient Methods (1990s)"] --> DPG["DPG (2014)"]
    PG --> TRPO["TRPO (2015)"]
    
    DPG --> DDPG["DDPG (2016)"]
    
    TRPO --> PPO["PPO (2017)"]
    TRPO --> ACKTR["ACKTR (2017)"]
    
    DDPG --> TD3["TD3 (2018)"]
    DDPG --> SAC["SAC (2018)"]
    
    AC["Actor-Critic Methods (2000s)"] --> A3C["A3C (2016)"]
    AC --> ACKTR
    
    classDef modern fill:#f9f,stroke:#333,stroke-width:1px;
    class PPO,ACKTR,TD3,SAC modern;
```

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored approximation.md, papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md, papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md, papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

## Performance Considerations

When selecting an algorithm for a specific reinforcement learning task, consider these factors:

1. **Sample efficiency**: Off-policy methods (SAC, TD3) generally require fewer environment interactions
2. **Stability**: Trust region methods (TRPO, PPO, ACKTR) typically provide more stable training
3. **Exploration**: Maximum entropy methods (SAC) offer better exploration in complex environments
4. **Action space**: For continuous action spaces, consider SAC, TD3, or PPO
5. **Computation resources**: A3C leverages parallel computing effectively
6. **Hyperparameter sensitivity**: PPO tends to be more robust to hyperparameter choices than TRPO

The choice of algorithm should be guided by the specific requirements and constraints of your reinforcement learning task.

Sources: papers/Policy_gradient/Proximal Policy Optimization Algorithms.md, papers/Policy_gradient/Trust Region Policy Optimization.md, papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md, papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md, papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md

---

# Page: Errata and Updates

# Errata and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errata.md](docs/errata.md)
- [docs/res/4-10.png](docs/res/4-10.png)
- [docs/res/4-11.png](docs/res/4-11.png)
- [docs/res/4-14.png](docs/res/4-14.png)
- [docs/res/4-19.png](docs/res/4-19.png)
- [docs/res/4-4.png](docs/res/4-4.png)
- [docs/res/9-4.png](docs/res/9-4.png)
- [docs/res/Markov_chain.png](docs/res/Markov_chain.png)
- [docs/res/yanggao.png](docs/res/yanggao.png)

</details>



This page documents the errata and update system for the EasyRL textbook. It explains how corrections, clarifications, and improvements are tracked and implemented across different printings of the book, ensuring readers have access to the most accurate and up-to-date information.

## Purpose and Scope

The EasyRL errata system maintains a comprehensive record of all identified errors and subsequent corrections in the printed textbook. This system serves to:

- Document known errors or imprecisions in the printed material
- Provide readers with access to corrections relevant to their specific book edition
- Track improvements between different printings of the book
- Maintain consistency between the textbook content and the code repository

The errata document in this repository is primarily focused on the Chinese version of the EasyRL book, with corrections organized by printing edition.

Sources: [docs/errata.md:1-4]()

## Understanding the Errata Structure

The errata document is organized chronologically by printing edition, with the most recent printings listed first. For each printing, there is a section containing all corrections made since that printing.

### Errata Document Organization

```mermaid
flowchart TD
    Root["Errata Document"] --> Print1["1st Edition, 15th Printing (2025.03)"]
    Root --> Print2["1st Edition, 14th Printing (2025.02)"]
    Root --> Print3["1st Edition, 8th Printing (2023.11)"]
    Root --> Print4["1st Edition, 7th Printing (2023.10)"]
    Root --> Print5["1st Edition, 6th Printing (2023.06)"]
    Root --> Print6["Earlier Printings"]
    
    Print2 --> C1["Page 17: Terminology updates"]
    Print2 --> C2["Page 135: Algorithm clarifications"]
    Print2 --> C3["Page 136: Formula corrections"]
    
    Print3 --> C4["Cover: Author credentials"]
    Print3 --> C5["Symbol table additions"]
    Print3 --> C6["Author information updates"]
    
    Print4 --> C7["Page 147: Figure replacement"]
    Print4 --> C8["Pages 217-222: Terminology standardization"]
```

Sources: [docs/errata.md:5-34]()

## How to Use the Errata

The errata document begins with these instructions:

> **How to use the errata?** First identify your book's printing, then check the index for that printing in the table below. All errata listed for that printing and later are relevant to your book. Errata from earlier printings have already been corrected in your edition.

This means readers should:

1. First identify their book's printing edition (typically found on the copyright page)
2. Locate the corresponding section in the errata document
3. Apply all corrections listed for their printing and any subsequent printings
4. Note that corrections from earlier printings have already been incorporated into their edition

### Errata Application Process

```mermaid
sequenceDiagram
    participant Reader
    participant Errata as "Errata Document"
    participant Book as "Your Book Copy"
    
    Reader->>Book: Check printing edition (copyright page)
    Reader->>Errata: Find section for your printing
    Errata->>Reader: Provide applicable corrections
    Reader->>Book: Apply corrections to your copy
    Note over Reader,Book: Ignore corrections from earlier printings<br>(already fixed in your edition)
```

Sources: [docs/errata.md:3-4]()

## Types of Corrections

The errata document contains several categories of corrections:

### Common Correction Types

```mermaid
flowchart TD
    Types["Correction Types"] --> Text["Textual Corrections"]
    Types --> Math["Mathematical Formulas"]
    Types --> Figures["Diagram/Figure Updates"]
    Types --> Terms["Terminology Standardization"]
    Types --> Info["Author/Publication Information"]
    
    Text --> T1["Typos"]
    Text --> T2["Grammar"]
    Text --> T3["Clarity Improvements"]
    
    Math --> M1["Equation Corrections"]
    Math --> M2["Symbol Updates"]
    Math --> M3["Formula Reformatting"]
    
    Figures --> F1["Image Replacements"]
    Figures --> F2["Caption Updates"]
    
    Terms --> TM1["Consistent Naming"]
    Terms --> TM2["Technical Term Updates"]
```

Sources: [docs/errata.md:9-245]()

## Notable Examples from the Errata

Here are representative examples of corrections from recent printings:

### Terminology Updates
- Page 17: "Q-learning, Sarsa, etc." → "Q-learning, Sarsa, Deep Q-Network, etc."
- Pages 217-222: "gold state" → "goal state" (multiple instances)

### Mathematical Corrections
- Page 36: Formula (2.4) corrected to represent return calculation properly
- Page 136: Formula (5.19) for PPO algorithm corrected

### Figure Replacements
- Pages 35 & 41: Markov chain diagram updated with missing transition arrows
- Page 147: Figure 6.7 replaced with correct labels for "action value" 

### Author Information Updates
- Author Wang Qi: Research focus updated from "deep learning, data mining" to "reinforcement learning, computer vision"

Sources: [docs/errata.md:9-245](), [docs/res/Markov_chain.png](), [docs/res/4-10.png](), [docs/res/4-11.png](), [docs/res/4-14.png](), [docs/res/4-19.png](), [docs/res/9-4.png]()

## Integration with Code Repository

The errata system maintains consistency between the textbook and the code repository. When corrections involve code examples, both the book and repository are updated to ensure alignment.

### Errata and Code Repository Relationship

```mermaid
flowchart LR
    Book["EasyRL Textbook"] --> CodeExamples["Code Examples"]
    Book --> Errors["Potential Errors"]
    
    CodeExamples --> RepoCode["Repository Code"]
    Errors --> ErrataDoc["Errata Document"]
    
    ErrataDoc --> NextPrint["Updated Printings"]
    ErrataDoc --> CodeFix["Code Repository Updates"]
    
    RepoCode -.-> CodeFix
    CodeFix --> RepoCode
    
    NextPrint --> Book
```

This bidirectional relationship ensures that:
1. Code corrections are properly documented in the errata
2. Repository code remains synchronized with textbook examples
3. Future printings incorporate all identified fixes
4. Readers can find corrections for any code examples they're implementing

Sources: [docs/errata.md:100-103]()

## Errata Management Process

The process for identifying, documenting, and implementing corrections involves several stakeholders:

### Errata Lifecycle

```mermaid
flowchart TD
    Identify["Error Identified"] --> Verify["Verify Error"]
    Verify --> Document["Document in Errata"]
    Document --> NextPrint["Implement in Next Printing"]
    
    Identify -- "Code-related error" --> CodeCheck["Check Repository Code"]
    CodeCheck --> CodeUpdate["Update Code if Needed"]
    CodeUpdate --> Document
    
    subgraph "Sources"
        Readers["Readers"]
        Authors["Authors"]
        Maintainers["Repository Maintainers"]
    end
    
    Readers --> Identify
    Authors --> Identify
    Maintainers --> Identify
```

This process ensures:
1. All identified errors are verified before documentation
2. Code examples in the repository are kept consistent with the book
3. Future printings incorporate all previous corrections
4. The errata document provides a complete historical record

Sources: [docs/errata.md:1-4]()

## Recent Significant Updates

The most recent significant updates from the errata document include:

### 14th Printing (February 2025)
- Terminology clarifications for reinforcement learning concepts
- Correction of Formula 5.19 (PPO algorithm) 
- Clarifications of algorithm descriptions

### 8th Printing (November 2023)
- Updates to author credentials
- Addition of important mathematical symbols to the symbol table
- Correction of Formula 2.4 (return definition)

### 7th Printing (October 2023)
- Replacement of Figure 6.7 with an improved version
- Standardization of terminology ("goal state" instead of "gold state")

Sources: [docs/errata.md:35-96]()

## Accessing the Errata

The complete errata document is maintained in the repository at `docs/errata.md`. While the document is written in Chinese (matching the language of the textbook), its structure is clear enough for all users to navigate.

If you identify an error in the book that isn't already documented:
1. Check the latest errata document to confirm it's not already listed
2. Submit the information including:
   - Page number and printing edition
   - The incorrect text or content
   - The suggested correction
   - Any reasoning or references for the correction

Sources: [docs/errata.md:1-4]()