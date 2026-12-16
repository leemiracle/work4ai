# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Deep Reinforcement Learning repository by Udacity. The repository serves as a complete educational resource for understanding, implementing, and experimenting with various reinforcement learning algorithms, from foundational concepts to advanced deep reinforcement learning techniques.

## Purpose and Scope

The repository contains tutorials, project environments, and implementation examples designed to support Udacity's Deep Reinforcement Learning Nanodegree program. It provides a structured learning path that progresses from classical reinforcement learning methods to state-of-the-art deep reinforcement learning algorithms, all implemented in Python and PyTorch.

The material covers:
- Reinforcement learning fundamentals
- Deep reinforcement learning algorithms
- Environment setup and integration
- Project implementations for hands-on learning
- Real-world applications including robotics and finance

For detailed information about specific algorithms, see [Reinforcement Learning Algorithms](#2), and for environment details, see [Environments](#3).

Sources: [README.md:6-11]()

## Repository Organization

The repository is structured around three main components:

```mermaid
graph TD
    Root["Deep Reinforcement Learning Repository"]
    Tutorials["Tutorials"]
    Projects["Labs/Projects"]
    Resources["Resources"]
    
    Root --> Tutorials
    Root --> Projects
    Root --> Resources
    
    Tutorials --> BasicAlgorithms["Basic RL Algorithms"]
    Tutorials --> AdvancedAlgorithms["Deep RL Algorithms"]
    Tutorials --> Applications["Applications"]
    
    BasicAlgorithms --> DynamicProgramming["Dynamic Programming"]
    BasicAlgorithms --> MonteCarlo["Monte Carlo Methods"]
    BasicAlgorithms --> TD["Temporal-Difference Methods"]
    BasicAlgorithms --> Discretization["Discretization"]
    BasicAlgorithms --> TileCoding["Tile Coding"]
    
    AdvancedAlgorithms --> DQN["Deep Q-Network"]
    AdvancedAlgorithms --> DDPG["Deep Deterministic Policy Gradients"]
    AdvancedAlgorithms --> REINFORCE["REINFORCE"]
    AdvancedAlgorithms --> HillClimbing["Hill Climbing"]
    AdvancedAlgorithms --> CEM["Cross-Entropy Method"]
    AdvancedAlgorithms --> PPO["Proximal Policy Optimization"]
    
    Applications --> Robotics["Robotics"]
    Applications --> Finance["Finance"]
    
    Projects --> Navigation["Navigation"]
    Projects --> ContinuousControl["Continuous Control"]
    Projects --> CollabCompet["Collaboration and Competition"]
    
    Resources --> Cheatsheet["RL Cheatsheet"]
```

Sources: [README.md:12-45]()

### Tutorials
The tutorials section contains implementations of various reinforcement learning algorithms, progressing from fundamental techniques to advanced methods. Each tutorial typically includes a Jupyter notebook with detailed explanations, code implementations, and demonstrations. These implementations are designed for learning purposes and use standard reinforcement learning environments.

### Labs/Projects
The projects provide concrete applications of reinforcement learning techniques in rich simulation environments. Built on Unity ML-Agents, these projects offer opportunities to apply learned algorithms to challenging control tasks including navigation, continuous control of robotic arms, and multi-agent cooperation/competition.

### Resources
Additional learning materials, including a comprehensive reinforcement learning cheatsheet to guide your studies.

Sources: [README.md:14-45]()

## Algorithm Implementations

The repository covers a broad spectrum of reinforcement learning algorithms, ranging from classical approaches to modern deep reinforcement learning techniques:

| Category | Algorithms | Environments | Implementation Path |
|----------|------------|--------------|---------------------|
| **Basic Methods** | Dynamic Programming | FrozenLake | dynamic-programming/ |
|  | Monte Carlo Methods | Blackjack | monte-carlo/ |
|  | Temporal-Difference | CliffWalking | temporal-difference/ |
|  | Discretization | MountainCar | discretization/ |
|  | Tile Coding | Acrobot | tile-coding/ |
| **Policy-Based** | Hill Climbing | CartPole | hill-climbing/ |
|  | Cross-Entropy Method | MountainCarContinuous | cross-entropy/ |
|  | REINFORCE | CartPole | reinforce/ |
|  | PPO | Various | *(Coming soon)* |
| **Value-Based** | DQN | LunarLander, Navigation | dqn/ |
| **Actor-Critic** | DDPG | Pendulum, BipedalWalker, Reacher | ddpg-pendulum/, p2_continuous-control/ |
| **Multi-Agent** | Multi-Agent DDPG | Tennis, Soccer | p3_collab-compet/ |
| **Applications** | DDPG for Finance | Portfolio Optimization | finance/ |

Sources: [README.md:18-32](), [README.md:48-66]()

## Environment Integration

The repository integrates with two primary simulation frameworks:

```mermaid
graph LR
    subgraph "Environment Integration"
        Repo["Repository Code"]
        
        Repo --> OpenAI["OpenAI Gym Interface"]
        Repo --> Unity["Unity ML-Agents Interface"]
        
        OpenAI --> Classic["Classic Control Environments"]
        OpenAI --> Box2D["Box2D Environments"]
        OpenAI --> ToyText["Toy Text Environments"]
        
        Unity --> Navigation["Navigation Environment"]
        Unity --> Reacher["Reacher Environment"]
        Unity --> Tennis["Tennis Environment"]
        Unity --> Soccer["Soccer Environment"]
        
        subgraph "Environment API"
            Agent["Agent Interface"]
            State["State Space"]
            Action["Action Space"]
            Reward["Reward Function"]
            Step["Environment Step"]
            
            Agent --> State
            Agent --> Action
            Agent --> Reward
            Agent --> Step
        end
        
        OpenAI -.- Agent
        Unity -.- Agent
    end
```

### OpenAI Gym
Used primarily for standardized reinforcement learning benchmarks and classic control problems. The repository includes solutions for:
- Classic Control (CartPole, Pendulum, MountainCar)
- Box2D (BipedalWalker, LunarLander)
- Toy Text (FrozenLake, Blackjack, CliffWalking)

### Unity ML-Agents
Used for more complex, visually rich environments with realistic physics. The repository includes custom environments for:
- Navigation (Banana collection)
- Continuous Control (Reacher robotic arm, Crawler)
- Collaboration and Competition (Tennis, Soccer)

Sources: [README.md:38-41](), [README.md:48-66]()

## Deep Reinforcement Learning Architecture

The repository implements several deep reinforcement learning architectures. Here's a high-level overview of one key architecture, the Deep Deterministic Policy Gradient (DDPG) implementation:

```mermaid
graph TB
    subgraph "DDPG Implementation Architecture"
        Agent["DDPGAgent Class"]
        
        Agent --> ActorNet["Actor Network"]
        Agent --> CriticNet["Critic Network"]
        Agent --> TargetActorNet["Target Actor Network"]
        Agent --> TargetCriticNet["Target Critic Network"]
        Agent --> ReplayBuffer["Replay Buffer"]
        Agent --> OUNoise["OUNoise (Exploration)"]
        
        subgraph "Agent-Environment Loop"
            Env["Environment"]
            Env -- "State" --> Agent
            Agent -- "Action" --> Env
            Env -- "Reward, Next State" --> Agent
            Agent -- "Experience Tuple (s,a,r,s')" --> ReplayBuffer
        end
        
        subgraph "Learning Process"
            ReplayBuffer -- "Sample Batch" --> Agent
            Agent -- "Soft Update" --> TargetActorNet
            Agent -- "Soft Update" --> TargetCriticNet
            ActorNet -- "Policy Gradient" --> Agent
            CriticNet -- "TD Error" --> Agent
        end
    end
```

This architecture is used in various implementations throughout the repository, including the continuous control projects and finance applications.

Sources: [README.md:29-31](), [README.md:40](), [README.md:55-58]()

## Technical Requirements and Setup

The repository is implemented using:
- Python 3.6
- PyTorch 0.4
- OpenAI Gym
- Unity ML-Agents

A complete dependency setup process is provided in the repository to create a consistent environment for running the code.

Sources: [README.md:68-104]()

## Repository Applications and Benchmarks

The repository demonstrates reinforcement learning in various domains:

1. **Classic Control Problems**: Solutions for standard benchmarks like CartPole, Pendulum, and MountainCar.

2. **Robotic Control**: Implementations for controlling robotic arms (Reacher), walkers (Crawler, BipedalWalker), and other articulated systems.

3. **Multi-Agent Systems**: Tennis and Soccer environments demonstrating cooperation and competition between multiple agents.

4. **Financial Applications**: Portfolio optimization using reinforcement learning techniques.

5. **Custom Projects**: Navigation, Continuous Control, and Collaboration/Competition projects built with Unity ML-Agents.

The implementations in this repository achieve state-of-the-art performance on many benchmark environments, as detailed in the OpenAI Gym Benchmarks section.

Sources: [README.md:48-66]()

## Getting Started

To begin using this repository:

1. Clone the repository
2. Set up the Python environment following the detailed instructions
3. Start with basic tutorials before advancing to more complex implementations
4. Explore the projects and benchmarks to understand practical applications

For setup instructions and environment configuration details, see [Setup and Resources](#5).

Sources: [README.md:68-104]()

---

# Page: Reinforcement Learning Algorithms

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

# Page: DDPG (Deep Deterministic Policy Gradients)

# DDPG (Deep Deterministic Policy Gradients)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg-bipedal/DDPG.ipynb](ddpg-bipedal/DDPG.ipynb)
- [ddpg-bipedal/ddpg_agent.py](ddpg-bipedal/ddpg_agent.py)
- [finance/ddpg_agent.py](finance/ddpg_agent.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradients (DDPG) algorithm implementation within the Udacity deep reinforcement learning repository. DDPG is a model-free, off-policy algorithm that combines ideas from Deep Q-Networks (DQN) and policy gradients to handle continuous action spaces. This page covers the algorithm's theory, implementation architecture, and applications within the repository.

For information about other actor-critic methods, see [Actor-Critic Models](#2.2).

## 1. Introduction to DDPG

DDPG was introduced in the paper "Continuous control with deep reinforcement learning" by Lillicrap et al. (2015) as a way to apply the success of Deep Q-learning to continuous action spaces. It's particularly useful for control tasks with continuous action spaces, such as robotic manipulation, locomotion, and autonomous navigation.

The algorithm combines four main concepts:
- Actor-critic architecture
- Deterministic policy gradients
- Experience replay
- Target networks with soft updates

```mermaid
flowchart TD
    subgraph "DDPG Core Concepts"
        A["Actor-Critic Architecture"] --> DDPG["DDPG Algorithm"]
        B["Deterministic Policy"] --> DDPG
        C["Experience Replay"] --> DDPG
        D["Target Networks"] --> DDPG
    end
    
    subgraph "Applications in Repository"
        DDPG --> E["BipedalWalker Environment"]
        DDPG --> F["Financial Portfolio Optimization"]
        DDPG --> G["Reacher Environment"]
    end
```

Sources: [ddpg-bipedal/DDPG.ipynb:7-11](), [ddpg-bipedal/ddpg_agent.py:22-53]()

## 2. Algorithm Overview

DDPG is designed to handle continuous action spaces where traditional Q-learning approaches fail. It employs two neural networks:

1. **Actor Network**: Directly maps states to a deterministic action.
2. **Critic Network**: Evaluates the action generated by the actor by estimating the Q-value.

The algorithm also employs "target" networks for both actor and critic to enhance training stability.

```mermaid
flowchart LR
    subgraph "DDPG Algorithm"
        State["Environment State"] --> Actor["Actor Network"]
        Actor --> Action["Action"]
        Action --> Environment["Environment"]
        Environment --> Reward["Reward"]
        Environment --> NextState["Next State"]
        
        State --> Critic["Critic Network"]
        Action --> Critic
        Critic --> QValue["Q-Value"]
        
        QValue --> ActorLoss["Actor Loss"]
        ActorLoss --> ActorUpdate["Update Actor"]
        
        NextState --> TargetActor["Target Actor"]
        TargetActor --> NextAction["Next Action"]
        NextState --> TargetCritic["Target Critic"]
        NextAction --> TargetCritic
        TargetCritic --> NextQ["Target Q-Value"]
        
        Reward --> CriticTarget["Critic Target = r + γ * NextQ"]
        NextQ --> CriticTarget
        CriticTarget --> CriticLoss["Critic Loss"]
        CriticLoss --> CriticUpdate["Update Critic"]
        
        ActorUpdate --> SoftUpdate["Soft Update Target Networks"]
        CriticUpdate --> SoftUpdate
    end
```

Sources: [ddpg-bipedal/ddpg_agent.py:78-119]()

## 3. Implementation Architecture

The DDPG implementation in this repository consists of several key components:

### 3.1. Core Components

```mermaid
classDiagram
    class Agent {
        +actor_local
        +actor_target
        +critic_local
        +critic_target
        +memory
        +noise
        +step()
        +act()
        +learn()
        +soft_update()
    }
    
    class Actor {
        +forward()
    }
    
    class Critic {
        +forward()
    }
    
    class ReplayBuffer {
        +memory
        +add()
        +sample()
    }
    
    class OUNoise {
        +state
        +reset()
        +sample()
    }
    
    Agent --> Actor : contains
    Agent --> Critic : contains
    Agent --> ReplayBuffer : contains
    Agent --> OUNoise : contains
```

Sources: [ddpg-bipedal/ddpg_agent.py:22-53](), [ddpg-bipedal/ddpg_agent.py:132-189]()

### 3.2. Key Hyperparameters

The implementation uses several important hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| BUFFER_SIZE | 1e6 | Replay buffer size |
| BATCH_SIZE | 128 | Minibatch size for training |
| GAMMA | 0.99 | Discount factor |
| TAU | 1e-3 | Soft update parameter for target networks |
| LR_ACTOR | 1e-4 | Learning rate for the actor network |
| LR_CRITIC | 3e-4 | Learning rate for the critic network |
| WEIGHT_DECAY | 0.0001 | L2 weight decay for critic network |

Sources: [ddpg-bipedal/ddpg_agent.py:12-18]()

## 4. Agent Components

### 4.1. Actor-Critic Architecture

The DDPG implementation uses an actor-critic architecture with four neural networks:

1. **Actor Local**: Determines the best action for a given state
2. **Actor Target**: Stabilizes training with delayed updates
3. **Critic Local**: Evaluates the action's quality via Q-value estimation
4. **Critic Target**: Stabilizes training with delayed updates

```mermaid
flowchart LR
    subgraph "Actor-Critic Architecture"
        subgraph "Actor"
            AL["Actor Local"] --> AT["Actor Target"]
        end
        
        subgraph "Critic"
            CL["Critic Local"] --> CT["Critic Target"]
        end
        
        AL --> Action
        S["State"] --> AL
        S --> CL
        Action["Action"] --> CL
        CL --> QValue["Q-Value"]
    end
```

Actor and critic networks are initialized in the agent's constructor with separate target networks:

```python
# Actor Network (w/ Target Network)
self.actor_local = Actor(state_size, action_size, random_seed).to(device)
self.actor_target = Actor(state_size, action_size, random_seed).to(device)
self.actor_optimizer = optim.Adam(self.actor_local.parameters(), lr=LR_ACTOR)

# Critic Network (w/ Target Network)
self.critic_local = Critic(state_size, action_size, random_seed).to(device)
self.critic_target = Critic(state_size, action_size, random_seed).to(device)
self.critic_optimizer = optim.Adam(self.critic_local.parameters(), lr=LR_CRITIC, weight_decay=WEIGHT_DECAY)
```

Sources: [ddpg-bipedal/ddpg_agent.py:38-46]()

### 4.2. Experience Replay

The `ReplayBuffer` class stores and samples experiences (state, action, reward, next_state, done) for training:

```mermaid
flowchart LR
    Agent --> |"add(s,a,r,s',d)"| RB["ReplayBuffer"]
    RB --> |"sample()"| Batch["Experience Batch"]
    Batch --> |"learn()"| Agent
```

The replay buffer is implemented as a fixed-size deque:

```python
self.memory = deque(maxlen=buffer_size)  # internal memory (deque)
```

Experience tuples are stored using a named tuple structure:

```python
self.experience = namedtuple("Experience", field_names=["state", "action", "reward", "next_state", "done"])
```

Sources: [ddpg-bipedal/ddpg_agent.py:154-191]()

### 4.3. Exploration with Ornstein-Uhlenbeck Noise

To ensure exploration in continuous action spaces, the implementation uses the Ornstein-Uhlenbeck noise process, which generates temporally correlated noise:

```mermaid
flowchart TD
    subgraph "Exploration Process"
        ActorOutput["Actor Output (Deterministic Action)"]
        OUNoise["Ornstein-Uhlenbeck Noise"]
        AddNoise["Add Noise to Action"]
        ClipAction["Clip Action to Valid Range"]
        
        ActorOutput --> AddNoise
        OUNoise --> AddNoise
        AddNoise --> ClipAction
        ClipAction --> FinalAction["Final Action"]
    end
```

The noise is applied in the `act()` method:

```python
if add_noise:
    action += self.noise.sample()
return np.clip(action, -1, 1)
```

Sources: [ddpg-bipedal/ddpg_agent.py:64-73](), [ddpg-bipedal/ddpg_agent.py:132-152]()

### 4.4. Soft Update Mechanism

To stabilize training, target networks are updated using a soft update mechanism, slowly blending local network weights into target networks:

```python
def soft_update(self, local_model, target_model, tau):
    """Soft update model parameters.
    θ_target = τ*θ_local + (1 - τ)*θ_target
    """
    for target_param, local_param in zip(target_model.parameters(), local_model.parameters()):
        target_param.data.copy_(tau*local_param.data + (1.0-tau)*target_param.data)
```

Sources: [ddpg-bipedal/ddpg_agent.py:119-130]()

## 5. DDPG Training Process

### 5.1. Training Loop

The training process involves the following steps:

```mermaid
flowchart TD
    Initialize["Initialize Agent"] --> ResetEnv["Reset Environment"]
    ResetEnv --> Loop["For each Episode"]
    Loop --> Step["For each Step"]
    Step --> SelectAction["Select Action with Noise"]
    SelectAction --> TakeAction["Take Action in Environment"]
    TakeAction --> Observe["Observe Reward and Next State"]
    Observe --> StoreExp["Store Experience in Buffer"]
    StoreExp --> CheckBuffer["Check if Buffer has enough samples"]
    CheckBuffer -- "Yes" --> LearnStep["Perform Learning Step"]
    CheckBuffer -- "No" --> NextStep["Move to Next Step"]
    LearnStep --> NextStep
    NextStep -- "Episode not done" --> SelectAction
    NextStep -- "Episode done" --> NextEpisode["Move to Next Episode"]
    NextEpisode --> ResetEnv
```

The core training loop is implemented in the `ddpg()` function in the DDPG notebook:

```python
def ddpg(n_episodes=2000, max_t=700):
    scores_deque = deque(maxlen=100)
    scores = []
    for i_episode in range(1, n_episodes+1):
        state = env.reset()
        agent.reset()
        score = 0
        for t in range(max_t):
            action = agent.act(state)
            next_state, reward, done, _ = env.step(action)
            agent.step(state, action, reward, next_state, done)
            state = next_state
            score += reward
            if done:
                break 
        scores_deque.append(score)
        scores.append(score)
        # Reporting and checkpoint saving
```

Sources: [ddpg-bipedal/DDPG.ipynb:110-139]()

### 5.2. Learning Process

The `learn()` method of the Agent class is responsible for updating the actor and critic networks:

1. **Update critic**:
   - Compute target Q-values using target networks
   - Update critic to minimize the mean squared error between expected and target Q-values

2. **Update actor**:
   - Compute actions according to current policy
   - Update policy to maximize expected Q-value

3. **Update target networks**:
   - Perform soft updates to both target networks

```python
def learn(self, experiences, gamma):
    states, actions, rewards, next_states, dones = experiences

    # Update critic
    actions_next = self.actor_target(next_states)
    Q_targets_next = self.critic_target(next_states, actions_next)
    Q_targets = rewards + (gamma * Q_targets_next * (1 - dones))
    Q_expected = self.critic_local(states, actions)
    critic_loss = F.mse_loss(Q_expected, Q_targets)
    self.critic_optimizer.zero_grad()
    critic_loss.backward()
    self.critic_optimizer.step()

    # Update actor
    actions_pred = self.actor_local(states)
    actor_loss = -self.critic_local(states, actions_pred).mean()
    self.actor_optimizer.zero_grad()
    actor_loss.backward()
    self.actor_optimizer.step()

    # Update target networks
    self.soft_update(self.critic_local, self.critic_target, TAU)
    self.soft_update(self.actor_local, self.actor_target, TAU)
```

Sources: [ddpg-bipedal/ddpg_agent.py:78-118]()

## 6. Applications in the Repository

### 6.1. BipedalWalker Environment

The DDPG implementation is used to train an agent for the BipedalWalker-v2 environment from OpenAI Gym, which involves controlling a bipedal robot to walk forward without falling:

```mermaid
flowchart LR
    subgraph "BipedalWalker Implementation"
        State["24 State Variables:\n- Hull Angle\n- Angular Velocity\n- Horizontal Speed\n- Vertical Speed\n- Position of Joints\n- Joints Angular Speed\n- Legs Contact with Ground\n- 10 lidar rangefinder measurements"]
        
        Action["4 Continuous Actions:\n- Hip Joint 1 Torque\n- Knee Joint 1 Torque\n- Hip Joint 2 Torque\n- Knee Joint 2 Torque"]
        
        Reward["Reward Components:\n- Forward Progress\n- Energy Usage Penalty\n- Falling Penalty"]
        
        State --> DDPGAgent["DDPG Agent"]
        DDPGAgent --> Action
        Action --> Env["BipedalWalker Environment"]
        Env --> Reward
        Env --> NextState["Next State"]
        NextState --> DDPGAgent
    end
```

Sources: [ddpg-bipedal/DDPG.ipynb:53-55]()

### 6.2. Finance Application

The repository also includes an adaptation of DDPG for financial applications:

```mermaid
flowchart TD
    subgraph "Finance DDPG Implementation"
        MarketState["Market State:\n- Prices\n- Volatilities\n- Other Market Features"]
        
        PortfolioState["Portfolio State:\n- Current Holdings\n- Cash Position\n- Performance Metrics"]
        
        TradingAction["Trading Actions:\n- Portfolio Allocation Changes\n- Position Sizes"]
        
        Reward["Financial Reward:\n- Returns\n- Risk-Adjusted Performance\n- Transaction Costs"]
        
        State["Combined State"] --> DDPGAgent["DDPG Agent"]
        MarketState --> State
        PortfolioState --> State
        
        DDPGAgent --> TradingAction
        TradingAction --> Market["Market Environment"]
        Market --> Reward
        Market --> NextMarketState["Next Market State"]
        Market --> NextPortfolioState["Next Portfolio State"]
        
        NextMarketState --> NextState["Next Combined State"]
        NextPortfolioState --> NextState
        NextState --> DDPGAgent
    end
```

The finance implementation has some specific modifications:

1. Action scaling to [0,1] range to represent portfolio allocations:
```python
action = (action + 1.0) / 2.0
return np.clip(action, 0, 1)
```

2. Different hyperparameters better suited for financial data:
```python
BUFFER_SIZE = int(1e4)  # Smaller buffer size
LR_CRITIC = 1e-3        # Higher critic learning rate
WEIGHT_DECAY = 0        # No weight decay
```

Sources: [finance/ddpg_agent.py:12-18](), [finance/ddpg_agent.py:72-74]()

## 7. Summary

DDPG is a powerful algorithm for continuous control tasks, combining the advantages of deep Q-learning with the ability to handle continuous action spaces. The implementation in this repository provides a flexible framework that can be applied to various problems such as robotic control and financial portfolio optimization.

Key strengths of DDPG:

1. **Continuous action spaces**: Can handle control problems with continuous actions.
2. **Sample efficiency**: Off-policy learning allows reuse of past experiences.
3. **Stability**: Target networks and experience replay improve training stability.
4. **Adaptability**: Works well across diverse domains from physical control to financial applications.

For a deeper understanding of the theoretical foundations, refer to the original paper by Lillicrap et al. (2015).

---

# Page: Actor-Critic Models

# Actor-Critic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finance/model.py](finance/model.py)
- [finance/text_images/Actor-Critic.png](finance/text_images/Actor-Critic.png)

</details>



This document explains the Actor-Critic architecture implemented in the deep reinforcement learning repository. Actor-Critic models combine policy-based and value-based reinforcement learning approaches, making them particularly effective for environments with continuous action spaces. For information about specific algorithm implementations that use Actor-Critic, such as DDPG, see [DDPG (Deep Deterministic Policy Gradients)](#2.1).

## General Architecture

Actor-Critic models consist of two main neural network components that work together:

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        E["Environment"] 
        A["Actor Network"] 
        C["Critic Network"]
        
        E -- "State s" --> A
        E -- "State s" --> C
        A -- "Action a" --> E
        A -- "Action a" --> C
        C -- "Q(s,a)" --> A
        E -- "Reward r" --> C
    end
```

- **Actor**: Implements the policy function π(s) → a, mapping states to actions
- **Critic**: Implements the value function Q(s,a), estimating the expected return of state-action pairs

The Actor determines what actions to take, while the Critic evaluates those actions. This division of labor allows the agent to learn in continuous action spaces while maintaining sample efficiency through value estimation.

Sources: `finance/model.py`

## Implementation Details

### Actor Network

The Actor is implemented as a neural network in the repository:

```mermaid
graph LR
    subgraph "Actor Network Implementation"
        S["State Input (state_size)"] 
        FC1["FC Layer 1 (fc1_units)"] 
        FC2["FC Layer 2 (fc2_units)"]
        FC3["FC Layer 3 (action_size)"]
        A["Action Output"]
        
        S --> FC1
        FC1 -- "ReLU" --> FC2
        FC2 -- "ReLU" --> FC3
        FC3 -- "tanh" --> A
    end
```

Key implementation details from the code:
- **Input**: State vector (state_size)
- **Hidden layers**: Two fully-connected layers with ReLU activation
- **Output**: Action vector with tanh activation to bound values to [-1, 1]
- **Default architecture**: 24 units in first hidden layer, 48 in second

The Actor class is implemented in the repository as follows:

```python
class Actor(nn.Module):
    """Actor (Policy) Model."""

    def __init__(self, state_size, action_size, seed, fc1_units=24, fc2_units=48):
        super(Actor, self).__init__()
        self.seed = torch.manual_seed(seed)
        self.fc1 = nn.Linear(state_size, fc1_units)
        self.fc2 = nn.Linear(fc1_units, fc2_units)
        self.fc3 = nn.Linear(fc2_units, action_size)
        self.reset_parameters()

    def forward(self, state):
        """Build an actor (policy) network that maps states -> actions."""
        x = F.relu(self.fc1(state))
        x = F.relu(self.fc2(x))
        return F.tanh(self.fc3(x))
```

Sources: [finance/model.py:12-41]()

### Critic Network

The Critic neural network evaluates state-action pairs:

```mermaid
graph LR
    subgraph "Critic Network Implementation"
        S["State Input (state_size)"]
        A["Action Input (action_size)"]
        FC1["FC Layer 1 (fcs1_units)"]
        FC2["FC Layer 2 (fc2_units)"]
        FC3["FC Layer 3 (1)"]
        Q["Q-Value Output"]
        
        S --> FC1
        FC1 -- "ReLU" --> FC2
        A --> FC2
        FC2 -- "ReLU" --> FC3
        FC3 --> Q
    end
```

Key implementation details:
- **Inputs**: State vector and action vector
- **Processing**: State is processed through the first layer before concatenation with the action
- **Hidden layers**: Two fully-connected layers with ReLU activation
- **Output**: Single Q-value representing the expected future rewards

The Critic class implementation:

```python
class Critic(nn.Module):
    """Critic (Value) Model."""

    def __init__(self, state_size, action_size, seed, fcs1_units=24, fc2_units=48):
        super(Critic, self).__init__()
        self.seed = torch.manual_seed(seed)
        self.fcs1 = nn.Linear(state_size, fcs1_units)
        self.fc2 = nn.Linear(fcs1_units+action_size, fc2_units)
        self.fc3 = nn.Linear(fc2_units, 1)
        self.reset_parameters()

    def forward(self, state, action):
        """Build a critic (value) network that maps (state, action) pairs -> Q-values."""
        xs = F.relu(self.fcs1(state))
        x = torch.cat((xs, action), dim=1)
        x = F.relu(self.fc2(x))
        return self.fc3(x)
```

Sources: [finance/model.py:44-74]()

### Weight Initialization

Both networks use specialized weight initialization to ensure stable learning:

```python
def hidden_init(layer):
    fan_in = layer.weight.data.size()[0]
    lim = 1. / np.sqrt(fan_in)
    return (-lim, lim)
```

- **Hidden layers**: Weights initialized uniformly in range [-1/√fan_in, 1/√fan_in]
- **Output layers**: Weights initialized uniformly in range [-3e-3, 3e-3]

This initialization scheme helps stabilize the initial learning phase by keeping outputs within a reasonable range.

Sources: [finance/model.py:7-10]()

## Role in DDPG Algorithm

DDPG (Deep Deterministic Policy Gradient) extends the Actor-Critic architecture with target networks and experience replay:

```mermaid
graph TD
    subgraph "DDPG with Actor-Critic"
        E["Environment"]
        AL["Actor Local"]
        AT["Actor Target"]
        CL["Critic Local"]
        CT["Critic Target"]
        RB["Replay Buffer"]
        
        E -- "State s" --> AL
        AL -- "Action a" --> E
        E -- "Reward r, Next State s'" --> RB
        
        RB -- "Sample (s,a,r,s')" --> CL
        RB -- "State s" --> AL
        RB -- "Next State s'" --> AT
        
        AT -- "Next Action a'" --> CT
        CT -- "Q(s',a')" --> CL
        CL -- "∇Q(s,a)" --> AL
        
        AL -. "Soft Update θ' ← τθ + (1-τ)θ'" .-> AT
        CL -. "Soft Update θ' ← τθ + (1-τ)θ'" .-> CT
    end
```

In DDPG, the Actor-Critic structure is enhanced with:
- **Target networks** for both Actor and Critic to stabilize learning
- **Experience replay** to break temporal correlations in the training data
- **Soft updates** to gradually blend the local and target networks

The Actor is trained to maximize Q(s,a) through the deterministic policy gradient, while the Critic is trained to minimize the TD error.

Sources: `finance/model.py`

## Applications in Continuous Control Tasks

Actor-Critic models are particularly well-suited for continuous control tasks, where the action space consists of continuous values:

| Environment | State Space | Action Space | Task |
|-------------|------------|-------------|------|
| Reacher | Position, rotation, velocity of arm joints | Torque applied to joints | Move to target location |
| Crawler | Joint angles, velocities | Joint torques | Move forward |
| BipedalWalker | Hull position, joint angles, lidar readings | Joint torques | Walk forward without falling |

The continuous action space is handled naturally by the Actor's output layer, which produces continuous values through the tanh activation function.

## Finance Applications

In the finance module, Actor-Critic is applied to portfolio optimization:

```mermaid
graph TD
    subgraph "Actor-Critic in Finance"
        MS["Market State"]
        AC["Actor Network"]
        CC["Critic Network"]
        TA["Trading Actions"]
        PL["Portfolio Performance"]
        
        MS --> AC
        AC --> TA
        MS --> CC
        TA --> CC
        TA --> PL
        PL -- "Reward Signal" --> CC
    end
```

- **Actor**: Determines optimal trading actions based on market state
- **Critic**: Evaluates expected return of trading decisions
- **State**: Market data including prices, volumes, technical indicators
- **Actions**: Trading decisions (buy/sell percentages)
- **Reward**: Portfolio performance metrics (returns, Sharpe ratio)

The Actor-Critic implementation in `finance/model.py` provides the neural network foundation for this application.

Sources: `finance/model.py`

## Advantages and Challenges

### Advantages

1. **Continuous Action Spaces**: Actor-Critic models handle continuous action spaces naturally
2. **Sample Efficiency**: More sample-efficient than pure policy gradient methods due to the Critic component
3. **Stability**: The value estimation from the Critic helps reduce variance in policy updates

### Challenges

1. **Complexity**: More complex than pure policy-based or value-based methods
2. **Parameter Sensitivity**: Performance can be sensitive to hyperparameter choices
3. **Training Stability**: Requires additional techniques (like target networks) to ensure stable learning

## Summary

Actor-Critic models in this repository provide a flexible framework for reinforcement learning in continuous action spaces. The implementation uses neural networks for both policy and value functions, with architectural choices designed for effective learning.

The primary applications include continuous control tasks and portfolio optimization in finance, both leveraging the ability to handle continuous state and action spaces effectively.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Overview

This document provides a technical overview of the various environments used for training reinforcement learning agents in the Udacity Deep Reinforcement Learning repository. In reinforcement learning, an environment represents the simulated space where agents learn by taking actions, receiving observations (states), and earning rewards.

The environments in this repository come from two primary sources:
1. **Unity ML-Agents**: Used for the main projects and complex simulation environments
2. **OpenAI Gym**: Used in tutorials and benchmark implementations

For information about the specific reinforcement learning algorithms that interact with these environments, see [Reinforcement Learning Algorithms](#2).

## Environment Classification

```mermaid
graph TD
    Environments["Reinforcement Learning Environments"]
    Environments --> UnityEnvironments["Unity ML-Agents Environments"]
    Environments --> GymEnvironments["OpenAI Gym Environments"]
    
    UnityEnvironments --> ContinuousControl["Continuous Control"]
    UnityEnvironments --> MultiAgent["Multi-Agent"]
    
    ContinuousControl --> Reacher["Reacher Environment"]
    ContinuousControl --> Crawler["Crawler Environment"]
    
    MultiAgent --> Tennis["Tennis Environment"]
    MultiAgent --> Soccer["Soccer Environment"]
    
    GymEnvironments --> ClassicControl["Classic Control"]
    GymEnvironments --> Box2d["Box2d"]
    GymEnvironments --> ToyText["Toy Text"]
    
    ClassicControl --> Acrobot["Acrobot-v1"]
    ClassicControl --> Cartpole["Cartpole-v0"]
    ClassicControl --> MountainCar["MountainCar-v0"]
    ClassicControl --> Pendulum["Pendulum-v0"]
    
    Box2d --> BipedalWalker["BipedalWalker-v2"]
    Box2d --> CarRacing["CarRacing-v0"]
    Box2d --> LunarLander["LunarLander-v2"]
    
    ToyText --> FrozenLake["FrozenLake-v0"]
    ToyText --> Blackjack["Blackjack-v0"]
    ToyText --> CliffWalking["CliffWalking-v0"]
```

Sources: [README.md:14-66]()

## Environment Interfaces

The diagram below shows the typical interaction pattern between an agent and an environment:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial_state
    
    loop Training
        Agent->>Environment: action
        Environment->>Environment: internal dynamics
        Environment->>Agent: next_state, reward, done, info
        
        alt if done
            Agent->>Environment: reset()
            Environment->>Agent: initial_state
        end
    end
```

### Interface Implementations

Different environment platforms implement slightly different interfaces:

```mermaid
classDiagram
    class Environment {
        +reset() state
        +step(action) state, reward, done, info
        +render()
        +close()
    }
    
    class GymEnvironment {
        +observation_space
        +action_space
        +reset() observation
        +step(action) observation, reward, done, info
    }
    
    class UnityEnvironment {
        +brain_names
        +reset(train_mode) info
        +step(action) info
    }
    
    Environment <|-- GymEnvironment
    Environment <|-- UnityEnvironment
    
    class BrainInfo {
        +vector_observations
        +rewards
        +local_done
    }
    
    class Brain {
        +vector_observation_space_size
        +vector_action_space_size
        +vector_action_descriptions
    }
    
    UnityEnvironment --> Brain
    UnityEnvironment --> BrainInfo
```

Sources: [README.md:83-89]()

## Unity ML-Agents Environments

Unity ML-Agents is a toolkit for creating reinforcement learning environments using the Unity game engine. These environments offer rich visual scenes and complex physics simulations.

### Continuous Control Environments

#### Reacher Environment

The Reacher environment features a double-jointed arm where the agent must move the arm's hand to target locations.

- **State Space**: 33 variables including position, rotation, velocity, and angular velocities
- **Action Space**: Vector of 4 continuous values representing torque applied to joints
- **Reward**: +0.1 for each step the agent's hand is in the target location
- **Goal**: The agent must maintain its position at the target location for as many time steps as possible.

#### Crawler Environment

The Crawler environment features a four-legged creature that must learn to walk forward without falling.

- **State Space**: 117 variables including position, rotation, velocity, and angular velocities of joints
- **Action Space**: Vector of 12 continuous values representing target rotations for the joints
- **Reward**: Function of forward velocity and penalties for inefficient movements
- **Goal**: The agent must walk forward as quickly and efficiently as possible.

### Multi-Agent Environments

#### Tennis Environment

The Tennis environment consists of two agents controlling rackets to bounce a ball over a net.

- **State Space**: 8 variables per agent, including position and velocity of the ball and racket
- **Action Space**: Vector of 2 continuous values representing movement toward the net and jumping
- **Reward**: +0.1 when an agent hits the ball over the net, -0.01 when an agent lets the ball hit the ground or hits it out of bounds
- **Goal**: The agents must keep the ball in play for as long as possible.

#### Soccer Environment

The Soccer environment consists of a small team of strikers and goalies competing against each other.

- **State Space**: Vector of observations per agent, including position, velocity, and orientation
- **Action Space**: Discrete set of actions for movement and shooting/blocking
- **Reward**: Customizable based on competition objectives (e.g., +1 for scoring a goal)
- **Goal**: Strikers try to score goals while goalies try to prevent goals.

Sources: [README.md:36-41]()

## OpenAI Gym Environments

OpenAI Gym provides a standardized interface for reinforcement learning environments. This repository uses several Gym environments for teaching fundamental RL concepts.

### Environment Categories

| Category | Description | Key Environments |
|----------|-------------|-----------------|
| **Classic Control** | Classic problems from control theory | Acrobot, Cartpole, MountainCar, Pendulum |
| **Box2d** | More complex physics using Box2D engine | BipedalWalker, CarRacing, LunarLander |
| **Toy Text** | Simple text-based environments | FrozenLake, Blackjack, CliffWalking |

### Notable Gym Environments

| Environment | Category | State Space | Action Space | Goal |
|-------------|----------|------------|--------------|------|
| Cartpole-v0 | Classic Control | 4 variables (position, velocity, angle, rotation) | 1 discrete value (left/right) | Balance a pole on a moving cart |
| MountainCar-v0 | Classic Control | 2 variables (position, velocity) | 1 discrete value (left, right, neutral) | Drive up a mountain |
| Pendulum-v0 | Classic Control | 3 variables (angle, angular velocity) | 1 continuous value (torque) | Keep pendulum upright |
| BipedalWalker-v2 | Box2d | 24 variables (lidar, joints, etc.) | 4 continuous values (joint torques) | Walk forward without falling |
| LunarLander-v2 | Box2d | 8 variables (position, velocity, angle, etc.) | 4 discrete values (engine thrusters) | Land safely on a landing pad |

Sources: [README.md:47-65]()

## Environment Usage in the Repository

The repository uses these environments in different contexts:

```mermaid
graph TD
    subgraph "Repository Structure"
        Tutorials["Tutorials"]
        Projects["Projects/Labs"]
        Benchmarks["OpenAI Gym Benchmarks"]
    end
    
    subgraph "Environment Usage"
        GymEnvs["OpenAI Gym Environments"]
        UnityEnvs["Unity ML-Agents Environments"]
    end
    
    Tutorials -->|"Uses for teaching algorithms"| GymEnvs
    Projects -->|"Uses for applied projects"| UnityEnvs
    Benchmarks -->|"Uses for performance comparison"| GymEnvs
    
    subgraph "Algorithms"
        BasicAlgs["Basic RL Algorithms"]
        DeepAlgs["Deep RL Algorithms"]
    end
    
    BasicAlgs -->|"Tested on"| GymEnvs
    DeepAlgs -->|"Tested on"| GymEnvs
    DeepAlgs -->|"Applied to"| UnityEnvs
```

Sources: [README.md:14-41]()

## Environment Setup and Usage

Setting up and using environments follows different patterns depending on the platform:

### OpenAI Gym Setup

```python
# Standard Gym setup pattern
import gym
env = gym.make('CartPole-v0')
state = env.reset()

# Training loop
for episode in range(num_episodes):
    state = env.reset()
    done = False
    while not done:
        action = agent.act(state)
        next_state, reward, done, info = env.step(action)
        agent.learn(state, action, reward, next_state, done)
        state = next_state
```

### Unity ML-Agents Setup

```python
# Unity ML-Agents setup pattern
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="Reacher.app")
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Training loop
for episode in range(num_episodes):
    env_info = env.reset(train_mode=True)[brain_name]
    states = env_info.vector_observations
    scores = np.zeros(len(env_info.agents))
    while True:
        actions = agent.act(states)
        env_info = env.step(actions)[brain_name]
        next_states = env_info.vector_observations
        rewards = env_info.rewards
        dones = env_info.local_done
        agent.learn(states, actions, rewards, next_states, dones)
        states = next_states
        scores += rewards
        if np.any(dones):
            break
```

Sources: [README.md:67-103]()

## Environment Properties Summary

| Environment | Source | Type | State Space | Action Space | Multi-Agent? |
|-------------|--------|------|------------|--------------|--------------|
| Reacher | Unity ML-Agents | Continuous Control | 33 variables | 4 continuous values | Optional (1 or 20 agents) |
| Crawler | Unity ML-Agents | Continuous Control | 117 variables | 12 continuous values | No |
| Tennis | Unity ML-Agents | Competitive | 8 variables per agent | 2 continuous values | Yes (2 agents) |
| Soccer | Unity ML-Agents | Competitive | Variable | Discrete actions | Yes (multiple agents) |
| Cartpole-v0 | OpenAI Gym | Classic Control | 4 variables | 1 discrete value | No |
| Pendulum-v0 | OpenAI Gym | Classic Control | 3 variables | 1 continuous value | No |
| BipedalWalker-v2 | OpenAI Gym | Box2d | 24 variables | 4 continuous values | No |
| LunarLander-v2 | OpenAI Gym | Box2d | 8 variables | 4 discrete values | No |

Sources: [README.md:36-65]()

## Installation and Dependencies

To use the environments, specific dependencies must be installed:

1. For OpenAI Gym environments:
   - Install OpenAI Gym with `pip install gym`
   - Install the classic control and box2d environment groups

2. For Unity ML-Agents environments:
   - Download the pre-compiled environment binaries from the Udacity course resources
   - Place these binaries in the appropriate project directories

For detailed installation instructions, see [Setup and Resources](#5).

Sources: [README.md:67-103]()

---

# Page: Continuous Control Environments

# Continuous Control Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2_continuous-control/README.md](p2_continuous-control/README.md)

</details>



## Purpose and Scope

This document describes the continuous control environments available in the deep reinforcement learning repository. These environments are designed for training agents to perform tasks with continuous action spaces, as opposed to discrete action spaces. For information about multi-agent environments, see [Multi-Agent Environments](#3.2).

## Overview of Continuous Control

Continuous control environments feature action spaces where actions are represented as vectors of real values within bounded ranges (typically [-1, 1]). These environments are well-suited for physical control tasks, robotics simulations, and other scenarios where fine-grained control is required.

```mermaid
graph TD
    subgraph "Continuous Control Environments"
        CC["Continuous Control"]
        Reacher["Reacher Environment"]
        Crawler["Crawler Environment"]
        Bipedal["BipedalWalker Environment"]
        
        CC --> Reacher
        CC --> Crawler
        CC --> Bipedal
        
        Reacher --> SingleAgent["Single Agent Version"]
        Reacher --> MultiAgent["Multi-Agent Version (20 agents)"]
    end
```

Sources: [p2_continuous-control/README.md:7-41]()

## Environment Characteristics

The continuous control environments in this repository share several key characteristics:

| Environment | Observation Space | Action Space | Reward Structure | Training Goal |
|-------------|-------------------|--------------|------------------|---------------|
| Reacher     | 33 variables (position, rotation, velocity, angular velocities) | 4-dimensional vector (torque for 2 joints) | +0.1 per step with hand at target | Maintain arm position at target location |
| Crawler     | Position, rotation, velocity of body parts | Torque applied to joints | Forward movement without falling | Learn to walk forward without falling |
| BipedalWalker | Position, velocity, contact data | Torque values for leg joints | Forward movement without falling | Develop stable walking gait |

Sources: [p2_continuous-control/README.md:11-17](), [p2_continuous-control/README.md:71-77]()

## Agent-Environment Interaction Model

The following diagram illustrates how agents interact with continuous control environments:

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    
    Note over A,E: Episode Start
    loop Each Timestep
        E->>A: State Observation (s_t)
        A->>A: Process State
        A->>E: Continuous Action Vector (a_t)
        E->>E: Process Action & Update Environment
        E->>A: Reward (r_t), Next State (s_{t+1}), Done Flag
    end
    Note over A,E: Episode End
```

Sources: [p2_continuous-control/README.md:15-17]()

## Environment Details

### Reacher Environment

The Reacher environment simulates a double-jointed robotic arm. The goal is to move the arm's hand to follow a target location that moves around in a 3D space.

```mermaid
graph TD
    subgraph "Reacher Environment Structure"
        ReacherEnv["Reacher Environment"]
        State["State Space (33 variables)"]
        Action["Action Space (4 variables)"]
        Reward["Reward System"]
        
        ReacherEnv --> State
        ReacherEnv --> Action
        ReacherEnv --> Reward
        
        State --> Position["Position Data"]
        State --> Rotation["Rotation Data"]
        State --> Velocity["Velocity Data"]
        State --> Angular["Angular Velocities"]
        
        Action --> Joint1["Torque - Joint 1 (2 values)"]
        Action --> Joint2["Torque - Joint 2 (2 values)"]
        
        Reward --> GoalReward["+0.1 when hand in target location"]
    end
```

#### Key Properties:
- **Observation Space**: 33 variables representing position, rotation, velocity, and angular velocities
- **Action Space**: 4-dimensional vector with values between -1 and 1, representing torque applicable to two joints
- **Reward**: +0.1 for each step that the agent's hand is in the goal location
- **Versions**:
  - Single agent version
  - Multi-agent version with 20 identical agents in separate copies of the environment

#### Solving Criteria:
- **Single Agent**: Average score of +30 over 100 consecutive episodes
- **Multi-Agent**: Average score of +30 over all agents for 100 consecutive episodes

Sources: [p2_continuous-control/README.md:11-25](), [p2_continuous-control/README.md:29-41]()

### Crawler Environment

The Crawler environment features a four-legged creature that must learn to walk forward without falling. This is a more challenging continuous control task.

```mermaid
graph TD
    subgraph "Crawler Environment Structure"
        CrawlerEnv["Crawler Environment"]
        State["State Space"]
        Action["Action Space"]
        Reward["Reward System"]
        
        CrawlerEnv --> State
        CrawlerEnv --> Action
        CrawlerEnv --> Reward
        
        State --> BodyPosition["Body Position Data"]
        State --> BodyRotation["Body Rotation Data"]
        State --> JointPositions["Joint Positions"]
        State --> Velocities["Velocities Data"]
        
        Action --> JointTorques["Torque Values for Joints"]
        
        Reward --> ForwardProgress["Forward Movement"]
        Reward --> StabilityPenalty["Penalties for Falling"]
    end
```

#### Key Properties:
- **Goal**: Teach a creature with four legs to walk forward without falling
- **Challenge Level**: More difficult than the Reacher environment
- **Training Approach**: Requires more complex policies to coordinate multiple limbs

Sources: [p2_continuous-control/README.md:69-77]()

### BipedalWalker Environment

The BipedalWalker environment is an OpenAI Gym environment where a two-legged robot must learn to walk forward without falling.

Note: This environment is part of the overall continuous control environments in the repository but is not detailed in the provided file. For more information, refer to the specific documentation for this environment.

## Environment Interaction Code Interface

Agents interact with these environments through a standard interface, allowing for consistent training implementations across different environments:

```mermaid
classDiagram
    class Environment {
        +reset() State
        +step(Action) Tuple[State, Reward, Done, Info]
        +close()
    }
    
    class Agent {
        +act(State) Action
        +step(State, Action, Reward, NextState, Done)
        +learn()
        +save_weights()
        +load_weights()
    }
    
    Environment --> Agent: provides State
    Agent --> Environment: sends Action
```

Sources: [p2_continuous-control/README.md:15-17]()

## Training Approaches

These continuous control environments can be tackled with various reinforcement learning algorithms:

1. **Policy Gradient Methods**: Such as REINFORCE and PPO (Proximal Policy Optimization)
2. **Actor-Critic Methods**: Such as DDPG (Deep Deterministic Policy Gradient) and TD3 (Twin Delayed DDPG)
3. **Distributed Training**: Multiple copies of environments can be used for algorithms like PPO, A3C, and D4PG

For specific implementation details on algorithms used with these environments, see [DDPG (Deep Deterministic Policy Gradients)](#2.1) and [Actor-Critic Models](#2.2).

Sources: [p2_continuous-control/README.md:19-25]()

## Environment Setup

All the continuous control environments in this repository can be downloaded and set up following the instructions provided in the respective sections:

- **Reacher Environment**: Available in both single-agent and multi-agent versions for various operating systems
- **Crawler Environment**: Available for Linux, Mac OSX, Windows (32-bit), and Windows (64-bit)
- **BipedalWalker Environment**: Part of the OpenAI Gym package

Special setup instructions are also available for AWS environments, including options for "headless" versions that don't require a visual display.

Sources: [p2_continuous-control/README.md:43-63](), [p2_continuous-control/README.md:79-87]()

---

# Page: Reacher Environment

# Reacher Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2_continuous-control/Continuous_Control.ipynb](p2_continuous-control/Continuous_Control.ipynb)
- [p2_continuous-control/README.md](p2_continuous-control/README.md)

</details>



## Purpose and Scope

This document details the Reacher environment used in the deep reinforcement learning repository. The Reacher environment is a continuous control task featuring a double-jointed robotic arm that must reach and maintain position at target locations in 3D space. This page covers the environment specifications, versions, interaction methods, and success criteria. For information about other continuous control environments like the Crawler environment, see [Crawler Environment](#3.1.2).

Sources: [p2_continuous-control/README.md:9-17]()

## Environment Overview

The Reacher environment is a Unity ML-Agents environment that simulates a double-jointed robotic arm. The arm is anchored at its base and can rotate around two joints to position its end effector (hand) in 3D space. A spherical target location appears at random positions around the arm, and the agent's goal is to move the arm's hand to the target location and maintain this position as long as possible.

### Visual Representation

```mermaid
graph TD
    subgraph "Reacher Environment"
        Base["Base (Fixed)"]
        Joint1["Joint 1 (Shoulder)"]
        Joint2["Joint 2 (Elbow)"]
        Hand["End Effector (Hand)"]
        Target["Target Location (Sphere)"]
        
        Base --> Joint1
        Joint1 --> Joint2
        Joint2 --> Hand
        
        Hand -.- Target
    end
```

Sources: [p2_continuous-control/README.md:11-15](), [p2_continuous-control/Continuous_Control.ipynb:78-85]()

## Technical Specifications

### Observation Space
The observation space consists of 33 continuous variables representing:
- Position of the arm segments
- Rotation of the joints
- Velocity of the arm
- Angular velocities of the joints

### Action Space
Each action is a 4-dimensional vector with values between -1 and 1:
- Dimensions 0-1: Torque applied to the first joint (shoulder)
- Dimensions 2-3: Torque applied to the second joint (elbow)

### Reward Structure
The agent receives a reward of +0.1 for each time step that the hand is at the target location. The task is episodic.

### Versions
The environment comes in two versions:
1. **Single-agent version**: Contains one robotic arm
2. **Multi-agent version**: Contains 20 identical, independent robotic arms in the same environment

```mermaid
graph LR
    subgraph "Reacher Environment Versions"
        SingleAgent["Single-Agent Version"]
        MultiAgent["Multi-Agent Version (20 Agents)"]
        
        SingleAgent --> |"Used for"|BasicAlgorithms["Standard RL Algorithms:
        - DDPG
        - Other single-agent methods"]
        
        MultiAgent --> |"Used for"|DistributedAlgorithms["Distributed RL Algorithms:
        - PPO
        - A3C
        - D4PG"]
    end
```

Sources: [p2_continuous-control/README.md:19-25](), [p2_continuous-control/Continuous_Control.ipynb:94-109]()

## Interacting with the Environment

### Initialization
The environment is initialized using the Unity ML-Agents interface. The environment initialization requires specifying the path to the appropriate executable for your operating system.

```python
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="path/to/Reacher.app")
```

### Environment-Agent Interaction Flow

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Reacher Environment"
    
    A->>E: Reset Environment
    E->>A: Initial State (33 dimensions)
    
    loop Episode
        A->>A: Select Action (4 dimensions)
        A->>E: Execute Action
        E->>E: Update Arm Position
        E->>E: Calculate Reward
        E->>A: Next State, Reward, Done
        
        alt If Episode Done
            A->>E: Reset Environment
        end
    end
```

### Basic Interaction Example
A basic interaction loop involves:
1. Resetting the environment to get the initial state
2. Choosing an action based on the current state
3. Sending the action to the environment
4. Receiving the next state, reward, and done status
5. Repeating until the episode ends

Sources: [p2_continuous-control/Continuous_Control.ipynb:48-73](), [p2_continuous-control/Continuous_Control.ipynb:124-146]()

## Success Criteria

The environment provides two different criteria for "solving" the task, depending on which version is used:

### Single-Agent Version
To solve the environment with a single agent, the agent must achieve an average score of +30 over 100 consecutive episodes.

### Multi-Agent Version
For the 20-agent version, the success criteria is slightly different:
- After each episode, calculate the average score across all 20 agents
- The environment is considered solved when the average of these average scores over 100 consecutive episodes is at least +30

## Environment Setup and Integration

### Environment Setup Flow

```mermaid
graph TD
    subgraph "Environment Setup"
        Download["Download Environment Binary"]
        Place["Place in p2_continuous-control/ folder"]
        Import["Import UnityEnvironment"]
        Init["Initialize Environment"]
        GetBrain["Get Default Brain"]
        Ready["Ready for Agent Interaction"]
        
        Download --> Place
        Place --> Import
        Import --> Init
        Init --> GetBrain
        GetBrain --> Ready
    end
```

### Integration with Reinforcement Learning Algorithms

The Reacher environment is designed to be used with various reinforcement learning algorithms, particularly those suitable for continuous control tasks:

| Algorithm | Description | Best For |
|-----------|-------------|----------|
| DDPG | Deep Deterministic Policy Gradient | Single-agent version |
| PPO | Proximal Policy Optimization | Multi-agent version |
| A3C | Asynchronous Advantage Actor-Critic | Multi-agent version |
| D4PG | Distributed Distributional DDPG | Multi-agent version |

The environment is part of Project 2 in the Deep Reinforcement Learning repository, focusing on continuous control tasks.

Sources: [p2_continuous-control/README.md:27-41](), [p2_continuous-control/README.md:45-62]()

## Code Interface

The following code shows how to initialize and interact with the Reacher environment:

```python
# Initialization
from unityagents import UnityEnvironment
import numpy as np

# Load the environment
env = UnityEnvironment(file_name="path/to/Reacher.app")

# Get the default brain (decision maker)
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Reset the environment
env_info = env.reset(train_mode=True)[brain_name]

# Get environment information
num_agents = len(env_info.agents)
action_size = brain.vector_action_space_size
states = env_info.vector_observations
state_size = states.shape[1]

# Interact with the environment
scores = np.zeros(num_agents)
while True:
    actions = np.random.randn(num_agents, action_size)  # Random actions
    actions = np.clip(actions, -1, 1)                   # Clip to valid range
    env_info = env.step(actions)[brain_name]            # Execute actions
    next_states = env_info.vector_observations          # Get next states
    rewards = env_info.rewards                          # Get rewards
    dones = env_info.local_done                         # Check if episode finished
    scores += rewards                                   # Update scores
    states = next_states                                # Set current states to next states
    if np.any(dones):                                   # Exit if episode finished
        break
```

Sources: [p2_continuous-control/Continuous_Control.ipynb:19-26](), [p2_continuous-control/Continuous_Control.ipynb:65-73](), [p2_continuous-control/Continuous_Control.ipynb:127-146]()

---

# Page: Crawler Environment

# Crawler Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2_continuous-control/Crawler.ipynb](p2_continuous-control/Crawler.ipynb)
- [p2_continuous-control/README.md](p2_continuous-control/README.md)

</details>



## Purpose and Scope

This document describes the Crawler environment, a Unity ML-Agents environment used for training reinforcement learning agents to perform continuous control tasks. The Crawler environment features a four-legged creature that must learn to walk forward without falling. It serves as an optional, more challenging extension to the Reacher environment covered in [Reacher Environment](#3.1.1).

Sources: [p2_continuous-control/README.md:70-75]()

## Overview

The Crawler environment presents a complex locomotion task where a creature with four legs must coordinate multiple joints to achieve forward movement. This environment is particularly useful for testing and developing algorithms that can handle high-dimensional continuous action spaces and complex coordination tasks.

![Crawler](https://user-images.githubusercontent.com/10624937/43851646-d899bf20-9b00-11e8-858c-29b5c2c94ccc.png)

Sources: [p2_continuous-control/README.md:72-75]()

## Environment Characteristics

### State and Action Spaces

The Crawler environment has the following characteristics:

| Feature | Description |
|---------|-------------|
| Agents | Multiple agents available (12 by default) |
| State Space | Vector observation space, high-dimensional |
| Action Space | Continuous, vector action space |
| Reward Function | Rewards for forward movement, penalties for inefficient movement |

Each agent observes its own state vector, which includes information about joint rotations, velocities, and positions. The action space consists of continuous torque values applied to the various joints of the creature.

Sources: [p2_continuous-control/Crawler.ipynb:90-105]()

### Environment-Agent Interaction

```mermaid
sequenceDiagram
    title "Crawler Environment Interaction Loop"
    participant "Agent" as agent
    participant "Crawler Environment" as env
    
    agent->>env: Initialize Environment
    env->>agent: Reset Environment (Initial State)
    loop Until Episode Ends
        agent->>env: Select Action (Torque Values)
        Note over agent,env: Actions clipped between -1 and 1
        env->>agent: Return Next State
        env->>agent: Return Reward
        env->>agent: Return Done Flag
        Note over agent: Update Policy Based on Experience
    end
```

Sources: [p2_continuous-control/Crawler.ipynb:126-142]()

## System Architecture

The Crawler environment integrates with the Unity ML-Agents framework, which facilitates communication between the Python reinforcement learning algorithms and the Unity simulation environment.

```mermaid
graph TD
    title "Crawler Environment System Architecture"
    
    subgraph "Python Layer"
        RL["Reinforcement Learning Algorithm"]
        API["Unity ML-Agents Python API"]
    end
    
    subgraph "Unity Environment"
        Brain["Crawler Brain"]
        Agents["Crawler Agents"]
        Physics["Physics Simulation"]
        Reward["Reward Calculation"]
    end
    
    RL <--> API
    API <--> Brain
    Brain <--> Agents
    Agents <--> Physics
    Agents <--> Reward
    
    class RL,API,Brain,Agents,Physics,Reward "";
```

Sources: [p2_continuous-control/Crawler.ipynb:24-25](), [p2_continuous-control/Crawler.ipynb:70-72]()

## Environment Setup

To use the Crawler environment, you must first download the appropriate version for your operating system and set up the environment.

### Download Links

The environment can be downloaded from the following links based on your operating system:

- Linux: [Crawler_Linux.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Linux.zip)
- Mac OSX: [Crawler.app.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler.app.zip)
- Windows (32-bit): [Crawler_Windows_x86.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Windows_x86.zip)
- Windows (64-bit): [Crawler_Windows_x86_64.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Windows_x86_64.zip)

For AWS users, a headless version is available: [Crawler_Linux_NoVis.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Linux_NoVis.zip)

Sources: [p2_continuous-control/README.md:79-87]()

### Initialization and Basic Usage

The following diagram illustrates the process of initializing and using the Crawler environment:

```mermaid
graph TD
    title "Crawler Environment Initialization and Usage"
    
    ImportPackages["Import Packages"]
    InitEnv["Initialize Environment"]
    GetBrain["Get Default Brain"]
    ResetEnv["Reset Environment"]
    GetStateSpace["Get State Space Information"]
    GetActionSpace["Get Action Space Information"]
    SelectActions["Select Actions"]
    StepEnv["Step Environment"]
    ProcessFeedback["Process Environment Feedback"]
    CloseEnv["Close Environment"]
    
    ImportPackages --> InitEnv
    InitEnv --> GetBrain
    GetBrain --> ResetEnv
    ResetEnv --> GetStateSpace
    GetStateSpace --> GetActionSpace
    GetActionSpace --> SelectActions
    SelectActions --> StepEnv
    StepEnv --> ProcessFeedback
    ProcessFeedback --"Loop until episode ends"--> SelectActions
    ProcessFeedback --"Episode ended"--> CloseEnv
    
    class ImportPackages,InitEnv,GetBrain,ResetEnv,GetStateSpace,GetActionSpace,SelectActions,StepEnv,ProcessFeedback,CloseEnv "";
```

Sources: [p2_continuous-control/Crawler.ipynb:23-158]()

### Code Example for Basic Interaction

To interact with the Crawler environment, you need to:

1. Import the necessary packages
2. Initialize the environment
3. Get the default brain
4. Reset the environment to get the initial state
5. Take actions and process feedback in a loop

The code for this is demonstrated in [p2_continuous-control/Crawler.ipynb:23-142]().

## Agent Structure and Control

The Crawler agent consists of a creature with four legs and multiple joints. Each joint can be controlled independently through the application of torques within the range of [-1, 1].

```mermaid
graph TD
    title "Crawler Agent Structure"
    
    Body["Body"]
    
    LegFL["Front Left Leg"]
    LegFR["Front Right Leg"]
    LegBL["Back Left Leg"]
    LegBR["Back Right Leg"]
    
    JointFL1["Front Left Hip Joint"]
    JointFL2["Front Left Knee Joint"]
    JointFR1["Front Right Hip Joint"]
    JointFR2["Front Right Knee Joint"]
    JointBL1["Back Left Hip Joint"]
    JointBL2["Back Left Knee Joint"]
    JointBR1["Back Right Hip Joint"]
    JointBR2["Back Right Knee Joint"]
    
    Body --- LegFL
    Body --- LegFR
    Body --- LegBL
    Body --- LegBR
    
    LegFL --- JointFL1
    LegFL --- JointFL2
    LegFR --- JointFR1
    LegFR --- JointFR2
    LegBL --- JointBL1
    LegBL --- JointBL2
    LegBR --- JointBR1
    LegBR --- JointBR2
    
    class Body,LegFL,LegFR,LegBL,LegBR,JointFL1,JointFL2,JointFR1,JointFR2,JointBL1,JointBL2,JointBR1,JointBR2 "";
```

Sources: [p2_continuous-control/README.md:72-75]()

## Training Process

Training an agent in the Crawler environment involves implementing a reinforcement learning algorithm that can handle continuous action spaces. Common algorithms suitable for this environment include:

- Deep Deterministic Policy Gradient (DDPG)
- Proximal Policy Optimization (PPO)
- Twin Delayed DDPG (TD3)
- Soft Actor-Critic (SAC)

```mermaid
graph LR
    title "Crawler Training Process"
    
    Initialize["Initialize Agent and Environment"]
    Collect["Collect Experience"]
    Update["Update Policy"]
    Evaluate["Evaluate Performance"]
    
    Initialize --> Collect
    Collect --> Update
    Update --> Collect
    Collect --"Periodically"--> Evaluate
    Evaluate --"Continue Training"--> Collect
    Evaluate --"Target Performance Reached"--> Finish["Finish Training"]
    
    class Initialize,Collect,Update,Evaluate,Finish "";
```

Sources: [p2_continuous-control/Crawler.ipynb:164-170]()

## Related Information

For more detailed information about reinforcement learning algorithms suitable for continuous control tasks, see [DDPG (Deep Deterministic Policy Gradients)](#2.1) and [Actor-Critic Models](#2.2).

For comparison with other continuous control environments, see [Reacher Environment](#3.1.1) and [BipedalWalker Environment](#3.1.3).

## Conclusion

The Crawler environment presents a challenging continuous control task that requires the coordination of multiple joints to achieve effective locomotion. It serves as an excellent testbed for advanced reinforcement learning algorithms that can handle high-dimensional continuous action spaces. By successfully training an agent in this environment, you demonstrate the ability to solve complex coordination problems using reinforcement learning techniques.

---

# Page: BipedalWalker Environment

# BipedalWalker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg-bipedal/DDPG.ipynb](ddpg-bipedal/DDPG.ipynb)

</details>



## Purpose and Scope

This document describes the BipedalWalker environment from OpenAI Gym, which is used in the deep reinforcement learning codebase for training agents to control a bipedal robot. The document covers the environment's key characteristics, state and action spaces, reward structure, and how it integrates with the DDPG (Deep Deterministic Policy Gradients) algorithm implementation in the repository. For a detailed explanation of the DDPG algorithm itself, see [DDPG (Deep Deterministic Policy Gradients)](#2.1).

Sources: [ddpg-bipedal/DDPG.ipynb:1-13]()

## Environment Overview

The BipedalWalker is a challenging continuous control environment from OpenAI Gym where a two-legged robot needs to learn to walk forward without falling. It provides a classic testbed for continuous control algorithms with a moderate level of complexity.

```mermaid
flowchart LR
    subgraph "BipedalWalker Environment"
        direction TB
        Agent["Agent (DDPG)"]
        Environment["BipedalWalker-v2"]
        
        Agent -->|"action (joint torques)"| Environment
        Environment -->|"state (observations)"| Agent
        Environment -->|"reward"| Agent
        Environment -->|"done signal"| Agent
    end
```

Sources: [ddpg-bipedal/DDPG.ipynb:52-56]()

## Environment Details

### State and Action Spaces

The BipedalWalker environment has continuous state and action spaces:

| Characteristic | Description |
|----------------|-------------|
| **State Space** | 24-dimensional vector representing hull angle, angular velocity, horizontal/vertical speed, position of joints, joint angular speeds, legs contact with ground, and lidar readings |
| **Action Space** | 4-dimensional vector controlling torque applied to the hip and knee joints (values between -1 and 1) |
| **Observation Shape** | `env.observation_space.shape[0]` (24) |
| **Action Shape** | `env.action_space.shape[0]` (4) |

In the repository, these dimensions are extracted and passed to the agent upon initialization:

```mermaid
flowchart TB
    subgraph "State and Action Spaces"
        BipedalWalker["BipedalWalker-v2"]
        StateSpace["State Space (24 dimensions)"]
        ActionSpace["Action Space (4 dimensions)"]
        DDPGAgent["DDPG Agent"]
        
        BipedalWalker --> StateSpace
        BipedalWalker --> ActionSpace
        
        StateSpace --> DDPGAgent
        ActionSpace --> DDPGAgent
    end
```

Sources: [ddpg-bipedal/DDPG.ipynb:52-56]()

### Reward Structure and Termination

The BipedalWalker environment has the following reward structure:

| Condition | Reward |
|-----------|--------|
| Moving forward | Positive reward proportional to forward velocity |
| Energy usage | Small negative reward for using motor torque |
| Falling over | -100 punishment |
| Reaching the flag | +300 reward |

The episode terminates when:
1. The agent reaches the far end of the track (success)
2. The agent falls over (failure)
3. Maximum episode length is reached (default 1600 steps)

Sources: [ddpg-bipedal/DDPG.ipynb:110-143]()

## Integration with DDPG

The BipedalWalker environment is used in conjunction with the DDPG algorithm in this repository. DDPG is an actor-critic, model-free algorithm that can handle continuous action spaces, making it suitable for this environment.

```mermaid
flowchart TB
    subgraph "DDPG-BipedalWalker Integration"
        Environment["BipedalWalker-v2"]
        Agent["DDPG Agent"]
        Actor["Actor Network"]
        Critic["Critic Network"]
        ReplayBuffer["Replay Buffer"]
        OUNoise["Ornstein-Uhlenbeck Noise"]
        
        Environment -->|"state"| Agent
        Agent -->|"action"| Environment
        Environment -->|"reward, next_state, done"| Agent
        
        Agent -->|"forward pass"| Actor
        Actor -->|"action"| Agent
        Agent -->|"forward pass"| Critic
        Critic -->|"Q-value"| Agent
        Agent -->|"store experience"| ReplayBuffer
        ReplayBuffer -->|"sample batch"| Agent
        OUNoise -->|"exploration noise"| Agent
    end
```

The training process follows these steps:
1. Initialize the environment and agent
2. For each episode:
   - Reset the environment and agent's noise process
   - For each timestep:
     - Select an action using the current policy with added noise for exploration
     - Execute the action and observe the next state, reward, and done flag
     - Store the experience tuple in replay buffer
     - Sample a batch of experiences and perform learning update
   - Track scores and save checkpoints periodically

Sources: [ddpg-bipedal/DDPG.ipynb:110-143]()

## Usage in the Repository

The BipedalWalker environment is used in the repository as follows:

### Environment Initialization

```python
env = gym.make('BipedalWalker-v2')
env.seed(10)  # For reproducibility
```

### Agent Initialization

```python
agent = Agent(state_size=env.observation_space.shape[0], 
              action_size=env.action_space.shape[0], 
              random_seed=10)
```

### Training Loop

The training loop runs for a specified number of episodes (default 2000) with a maximum number of timesteps per episode (default 700). The agent interacts with the environment, collects experiences, and learns from them.

### Visualizing the Trained Agent

After training, the agent's performance can be visualized by loading the saved weights and running the environment with the trained policy.

Sources: [ddpg-bipedal/DDPG.ipynb:52-56](), [ddpg-bipedal/DDPG.ipynb:110-143](), [ddpg-bipedal/DDPG.ipynb:159-174]()

## Training Performance

Training the DDPG agent on the BipedalWalker environment is challenging and typically requires many episodes to achieve good performance. The training results in the provided notebook show:

1. Initial episodes with negative scores (the agent falls frequently)
2. Gradual improvement over time as the agent learns
3. Final performance evaluated by average score over 100 consecutive episodes

The specific scores achieved will vary based on hyperparameter settings, network architectures, and random seed. The repository implementation saves checkpoints every 100 episodes to track progress.

```mermaid
flowchart LR
    subgraph "Training Process"
        Training["Training Loop"]
        Exploration["Exploration (OUNoise)"]
        Experience["Experience Collection"]
        Learning["Learning Updates"]
        Evaluation["Performance Evaluation"]
        Checkpoints["Model Checkpoints"]
        
        Training --> Exploration
        Exploration --> Experience
        Experience --> Learning
        Learning --> Evaluation
        Evaluation --> Checkpoints
        Checkpoints -.-> Training
    end
```

Sources: [ddpg-bipedal/DDPG.ipynb:110-143]()

## Challenges and Considerations

The BipedalWalker environment presents several challenges:

1. **Continuous state and action spaces**: Requires function approximation methods like neural networks
2. **High-dimensional state space**: 24 dimensions can make learning difficult
3. **Delayed rewards**: The agent needs to learn a sequence of actions for successful walking
4. **Complex dynamics**: Maintaining balance while maximizing forward movement is non-trivial
5. **Exploration-exploitation tradeoff**: Finding the right balance is crucial for learning

To address these challenges, the repository implementation uses:
- DDPG algorithm for handling continuous action spaces
- Ornstein-Uhlenbeck process for temporally correlated exploration noise
- Experience replay to break correlations between consecutive samples
- Soft updates for target networks to stabilize learning
- Appropriate network architectures for the actor and critic networks

Sources: [ddpg-bipedal/DDPG.ipynb:159-188]()

## Conclusion

The BipedalWalker environment provides a challenging testbed for continuous control algorithms. When combined with the DDPG implementation in this repository, it demonstrates how deep reinforcement learning can be applied to complex locomotion tasks. The environment's continuous state and action spaces, along with its physically realistic dynamics, make it a valuable benchmark for evaluating and improving reinforcement learning algorithms.

Sources: [ddpg-bipedal/DDPG.ipynb:180-188]()

---

# Page: Multi-Agent Environments

# Multi-Agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p3_collab-compet/README.md](p3_collab-compet/README.md)

</details>



## Purpose and Scope

This document provides an overview of multi-agent environments in the Deep Reinforcement Learning repository. Multi-agent environments are simulation spaces where multiple reinforcement learning agents can interact, either cooperatively or competitively. This page covers the general architecture of multi-agent environments, their key characteristics, and introduces the specific multi-agent environments available in this codebase. For detailed information about specific environments, see [Tennis Environment](#3.2.1) and [Soccer Environment](#3.2.2).

## Multi-Agent Reinforcement Learning Overview

Multi-agent reinforcement learning (MARL) extends traditional reinforcement learning by involving multiple learning agents that interact within a shared environment. This introduces additional complexity as agents must account for other agents' behavior, which may be changing as all agents learn simultaneously.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| Agent Interaction | Agents can interact directly or indirectly through the environment |
| Learning Paradigm | Cooperative, competitive, or mixed objectives |
| Observation Spaces | Each agent typically has its own local observation |
| Action Spaces | Actions from one agent affect the state and rewards of others |
| Non-stationarity | The environment appears non-stationary from each agent's perspective as other agents learn |

Sources: [p3_collab-compet/README.md:7-24]()

## Multi-Agent Environment Architecture

The multi-agent environments in this repository are built using the Unity ML-Agents framework, which provides a flexible architecture for implementing various reinforcement learning scenarios.

### Environment Structure

```mermaid
graph TD
    subgraph "Multi-Agent Environment Architecture"
        Env["Unity Environment"]
        Brain1["Brain 1"]
        Brain2["Brain 2"]
        Agent1["Agent 1"]
        Agent2["Agent 2"]
        Obs1["Local Observation 1"]
        Obs2["Local Observation 2"]
        Act1["Action 1"]
        Act2["Action 2"]
        Reward1["Reward 1"]
        Reward2["Reward 2"]
        
        Env --> Brain1
        Env --> Brain2
        Brain1 --> Agent1
        Brain2 --> Agent2
        
        Agent1 --> Obs1
        Agent2 --> Obs2
        Agent1 --> Act1
        Agent2 --> Act2
        Agent1 --> Reward1
        Agent2 --> Reward2
        
        Act1 --> Env
        Act2 --> Env
        Env --> Obs1
        Env --> Obs2
        Env --> Reward1
        Env --> Reward2
    end
```

**Diagram: Multi-Agent Environment Architecture**

Sources: [p3_collab-compet/README.md:15-17]()

In this architecture:
- Each agent receives its own local observation of the environment state
- Agents select actions based on their observations
- The environment processes all agents' actions simultaneously
- New observations and rewards are generated for each agent

## Available Multi-Agent Environments

The repository includes two primary multi-agent environments:

### Tennis Environment

The Tennis environment features two agents controlling rackets to bounce a ball over a net. This is a collaborative-competitive environment where agents must cooperate to keep the ball in play while competing for positive rewards.

Key characteristics:
- Two agents (racket controllers)
- Observation space: 8 variables (position and velocity of ball and racket)
- Action space: 2 continuous actions (movement and jumping)
- Rewards: +0.1 for hitting ball over net, -0.01 for dropping ball or hitting out of bounds
- Success criterion: Average score of +0.5 over 100 episodes

```mermaid
graph LR
    subgraph "Tennis Environment"
        Env["Tennis Environment"]
        Agent1["Agent 1 (Racket)"]
        Agent2["Agent 2 (Racket)"]
        Ball["Ball"]
        
        Agent1 <--> Env
        Agent2 <--> Env
        Ball <--> Env
        
        subgraph "Agent Interface"
            Obs["Local Observation (8 vars)"]
            Act["Actions (2 continuous)"]
            Rew["Reward"]
            
            Obs --> Act
            Act --> Rew
        end
        
        Agent1 --- Obs
        Agent2 --- Obs
    end
```

**Diagram: Tennis Environment Structure**

Sources: [p3_collab-compet/README.md:11-24]()

### Soccer Environment

The Soccer environment presents a more complex multi-agent scenario with teams of agents playing soccer against each other. This environment requires higher-level coordination between team members while competing against opposing agents.

For detailed information about these environments, see the dedicated pages: [Tennis Environment](#3.2.1) and [Soccer Environment](#3.2.2).

Sources: [p3_collab-compet/README.md:44-50]()

## Multi-Agent Training

Training multiple agents introduces unique challenges compared to single-agent environments. These challenges include:

1. **Non-stationarity**: From each agent's perspective, the environment appears to change as other agents learn and modify their policies
2. **Credit assignment**: Determining which agent's actions contributed to obtained rewards
3. **Exploration-exploitation balance**: More complex in multi-agent settings due to the combinatorial explosion of joint actions

```mermaid
graph TD
    subgraph "Multi-Agent Training Process"
        Env["Unity Multi-Agent Environment"]
        MADDPG["MADDPG Framework"]
        Agents["Multiple Agents"]
        Experience["Replay Buffer"]
        
        Agents -- "Actions" --> Env
        Env -- "Observations & Rewards" --> Agents
        Agents -- "Experiences" --> Experience
        Experience -- "Batches" --> MADDPG
        MADDPG -- "Policy Updates" --> Agents
        
        subgraph "MADDPG Components"
            ActorNetworks["Actor Networks (per agent)"]
            CriticNetworks["Critic Networks (per agent)"]
            
            ActorNetworks <--> CriticNetworks
        end
        
        MADDPG --- ActorNetworks
        MADDPG --- CriticNetworks
    end
```

**Diagram: Multi-Agent Training Process**

Sources: [p3_collab-compet/README.md:11-24]()

### Common Training Approaches

For multi-agent environments in this repository, the following approaches are commonly employed:

1. **Independent Learning**: Each agent learns independently, treating other agents as part of the environment
2. **Multi-Agent DDPG (MADDPG)**: Extension of DDPG for multi-agent settings where critics have access to all agents' observations and actions, but actors only use local information
3. **Parameter Sharing**: When agents have identical capabilities, sharing neural network parameters can accelerate learning
4. **Centralized Training with Decentralized Execution**: Training with full information, but executing with only local observations

## Implementation Considerations

When working with multi-agent environments in this repository, consider the following:

1. **Environment Reset**: Multi-agent environments need to be reset after episodes conclude
2. **Reward Collection**: Each agent receives its own rewards, which may need to be tracked separately
3. **Scoring**: For evaluation, a combined score is often computed (e.g., maximum or average of agent scores)
4. **Training Stability**: Multi-agent learning can be more unstable than single-agent scenarios, requiring careful hyperparameter tuning

## Conclusion

Multi-agent environments provide a platform for studying complex interaction dynamics between reinforcement learning agents. The repository includes environments ranging from simple two-agent scenarios (Tennis) to more complex team-based competition (Soccer). These environments support both cooperative and competitive learning paradigms, which can be addressed using specialized multi-agent reinforcement learning algorithms.

For practical implementation of agents for these environments, refer to the specific environment documentation and the respective training notebooks in the repository.

Sources: [p3_collab-compet/README.md:7-62]()

---

# Page: Tennis Environment

# Tennis Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p3_collab-compet/README.md](p3_collab-compet/README.md)
- [p3_collab-compet/Tennis.ipynb](p3_collab-compet/Tennis.ipynb)

</details>



This page documents the Tennis environment used in Project 3: Collaboration and Competition of the Deep Reinforcement Learning repository. It describes the technical specifications, interfaces, and usage patterns for this multi-agent Unity ML-Agents environment where two agents compete in a tennis match.

For information about other multi-agent environments like Soccer, see [Soccer Environment](#3.2.2).

## Overview

The Tennis environment provides a simulated tennis court where two agents control rackets to bounce a ball over a net. This environment demonstrates principles of multi-agent reinforcement learning with continuous action spaces and serves as a testbed for implementing algorithms that can learn cooperative-competitive behaviors.

```mermaid
graph TD
    subgraph "Tennis Environment"
        Environment["Unity Tennis Environment"]
        Agent1["Agent 1 (Racket 1)"]
        Agent2["Agent 2 (Racket 2)"]
        Ball["Ball"]
        Net["Net"]
        
        Environment --> Agent1
        Environment --> Agent2
        Environment --> Ball
        Environment --> Net
        
        Agent1 -.-> Ball
        Agent2 -.-> Ball
        Ball -.-> Net
    end
```

Sources: [p3_collab-compet/README.md:11-17](), [p3_collab-compet/Tennis.ipynb:79-83]()

## Environment Specifications

### Agents and Task

The environment consists of two racket-wielding agents that play tennis across a net. The objective for each agent is to keep the ball in play by hitting it over the net. The task is episodic, meaning it has distinct endpoints when certain conditions are met (such as the ball going out of bounds or hitting the ground).

### Observation Space

Each agent receives its own local observation consisting of 8 variables that represent:
- Position of the racket
- Velocity of the racket
- Position of the ball
- Velocity of the ball

The observation is a vector with 8 continuous values provided to each agent at every time step.

### Action Space

Each agent can perform 2 continuous actions:
1. Movement toward or away from the net (horizontal movement)
2. Jumping (vertical movement)

All action values must be in the range [-1, 1].

### Reward Structure

The reward system incentivizes agents to keep the ball in play:
- +0.1 reward when an agent hits the ball over the net
- -0.01 reward when an agent lets the ball hit the ground or hits it out of bounds

```mermaid
flowchart TD
    Start["Agent Action"] --> Decision{"Ball State?"}
    Decision -->|"Hit over net"| Reward1["Reward +0.1"]
    Decision -->|"Hit ground or out of bounds"| Reward2["Reward -0.01"]
    Reward1 --> NextState["Next State"]
    Reward2 --> NextState
```

Sources: [p3_collab-compet/README.md:15-17](), [p3_collab-compet/Tennis.ipynb:81-83]()

## Environment Interface

The Tennis environment is implemented using Unity ML-Agents and follows the standard interface for Unity environments in this repository.

### Initialization

To use the environment, first initialize it with the appropriate binary file for your operating system:

```mermaid
sequenceDiagram
    participant P as "Python Script"
    participant E as "UnityEnvironment"
    participant B as "Brain"
    participant A as "Agents"
    
    P->>E: "Initialize(file_name=Tennis.app)"
    E->>P: "Return environment instance"
    P->>E: "Get brain_name = env.brain_names[0]"
    P->>E: "Get brain = env.brains[brain_name]"
    P->>E: "Reset(train_mode=True)[brain_name]"
    E->>A: "Reset state"
    A->>P: "Return initial state observations"
```

Sources: [p3_collab-compet/Tennis.ipynb:23-25](), [p3_collab-compet/Tennis.ipynb:70-72]()

### Core Methods and Properties

The environment provides these key methods and properties:

| Method/Property | Description |
|-----------------|-------------|
| `reset(train_mode=True)` | Resets the environment and returns the initial state |
| `step(actions)` | Takes a step using the provided actions and returns the results |
| `close()` | Closes the environment |
| `brain_names` | List of available brain names in the environment |
| `brains` | Dictionary of brains, accessed by brain name |

### Environment Information Structure

When resetting or stepping through the environment, it returns an `env_info` object with these properties:

| Property | Description |
|----------|-------------|
| `vector_observations` | State observations for each agent |
| `rewards` | Rewards received by each agent |
| `local_done` | Boolean flags indicating if episode is done for each agent |
| `agents` | List of agent IDs |

Sources: [p3_collab-compet/Tennis.ipynb:94-109](), [p3_collab-compet/Tennis.ipynb:131-146]()

## Agent-Environment Interaction

The following diagram illustrates how agents interact with the Tennis environment:

```mermaid
flowchart TD
    subgraph "Agent-Environment Loop"
        Init["Initialize Environment"] --> Reset["Reset Environment"]
        Reset --> State["Receive Initial States"]
        State --> SelectAction["Select Actions\nactions = model(states)"]
        SelectAction --> ClipAction["Clip Actions to [-1,1]"]
        ClipAction --> Step["Environment Step\nenv_info = env.step(actions)"]
        Step --> NextState["Receive Next States\nnext_states = env_info.vector_observations"]
        NextState --> Reward["Receive Rewards\nrewards = env_info.rewards"]
        NextState --> Done["Check if Done\ndones = env_info.local_done"]
        Done -->|"Not Done"| UpdateState["Set states = next_states"]
        UpdateState --> SelectAction
        Done -->|"Done"| End["End Episode"]
    end
```

Sources: [p3_collab-compet/Tennis.ipynb:131-146]()

## Solving the Environment

The Tennis environment is considered solved when the agents achieve an average score of +0.5 over 100 consecutive episodes.

### Scoring Mechanism

1. After each episode, sum the rewards each agent received (without discounting)
2. Take the maximum of these two sums as the episode score
3. Calculate the average of these episode scores over the last 100 episodes
4. When this average reaches +0.5 or higher, the environment is considered solved

```mermaid
flowchart LR
    subgraph "Scoring System"
        R1["Agent 1 Rewards"]
        R2["Agent 2 Rewards"]
        Sum1["Sum Agent 1 Rewards"]
        Sum2["Sum Agent 2 Rewards"]
        Max["Max(Sum1, Sum2)"]
        Avg["Average over 100 episodes"]
        Goal["Goal: Average ≥ 0.5"]
        
        R1 --> Sum1
        R2 --> Sum2
        Sum1 --> Max
        Sum2 --> Max
        Max --> Avg
        Avg --> Goal
    end
```

Sources: [p3_collab-compet/README.md:19-24]()

## Using the Environment in Code

This section demonstrates the basic pattern for interacting with the Tennis environment:

### Basic Interaction Loop

```python
# Initialize environment
env = UnityEnvironment(file_name="Tennis.app")
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Reset environment
env_info = env.reset(train_mode=True)[brain_name]
states = env_info.vector_observations
num_agents = len(env_info.agents)
action_size = brain.vector_action_space_size
scores = np.zeros(num_agents)

# Action-observation loop
while True:
    actions = np.random.randn(num_agents, action_size)  # Replace with your agent's policy
    actions = np.clip(actions, -1, 1)                   # All actions between -1 and 1
    env_info = env.step(actions)[brain_name]            # Send actions to environment
    next_states = env_info.vector_observations          # Get next states
    rewards = env_info.rewards                          # Get rewards
    dones = env_info.local_done                         # Check if episode is done
    scores += rewards                                   # Update scores
    states = next_states                                # Update states
    
    if np.any(dones):                                   # Exit loop if episode is done
        break
```

Sources: [p3_collab-compet/Tennis.ipynb:131-146]()

## Additional Resources

The Tennis environment is part of the Unity ML-Agents toolkit's example environments. It can be downloaded from the repository for different operating systems:

- Linux: `Tennis_Linux.zip`
- Mac OSX: `Tennis.app.zip`
- Windows (32-bit): `Tennis_Windows_x86.zip`
- Windows (64-bit): `Tennis_Windows_x86_64.zip`

There is also a headless version available for training on cloud platforms without visualization requirements.

Sources: [p3_collab-compet/README.md:28-38]()

---

# Page: Soccer Environment

# Soccer Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p3_collab-compet/README.md](p3_collab-compet/README.md)
- [p3_collab-compet/Soccer.ipynb](p3_collab-compet/Soccer.ipynb)

</details>



## Purpose and Overview

This document details the Soccer environment, an advanced multi-agent reinforcement learning environment in the deep reinforcement learning repository. The Soccer environment is included as an optional challenge within Project 3: Collaboration and Competition, providing a more complex scenario beyond the Tennis environment.

The Soccer environment simulates a simplified soccer game where agents must learn both competitive and collaborative behaviors. If you're looking for information about other multi-agent environments like the Tennis environment, see [Tennis Environment](#3.2.1).

Sources: [p3_collab-compet/README.md:44-52]()

## Environment Description

The Soccer environment consists of a simulated soccer field where two teams compete against each other. Each team has both striker and goalie agents that must learn different strategies based on their roles. The environment is built using Unity ML-Agents, which provides a flexible framework for training intelligent agents.

### Environment Structure

```mermaid
graph TD
    subgraph "Soccer Environment Structure"
        Environment["SoccerEnvironment"]
        
        Environment --> Brains["Brain Types"]
        Environment --> Field["Soccer Field"]
        Environment --> Teams["Teams"]
        
        Brains --> GoalieBrain["GoalieBrain"]
        Brains --> StrikerBrain["StrikerBrain"]
        
        Teams --> BlueTeam["BlueTeam"]
        Teams --> PurpleTeam["PurpleTeam"]
        
        BlueTeam --> BlueGoalies["BlueGoalies"]
        BlueTeam --> BlueStrikers["BlueStrikers"]
        
        PurpleTeam --> PurpleGoalies["PurpleGoalies"]
        PurpleTeam --> PurpleStrikers["PurpleStrikers"]
    end
```

The Soccer environment is structured with two distinct "brain" types that control different types of agents:

1. **Goalie Brain**: Controls agents whose primary objective is to defend their goal
2. **Striker Brain**: Controls agents whose primary objective is to score goals

Each agent receives observations about the environment and must learn appropriate actions based on these observations to maximize team performance.

Sources: [p3_collab-compet/Soccer.ipynb:61-79]()

## State and Action Spaces

The Soccer environment features different state and action spaces for the goalie and striker agents, reflecting their distinct roles in the game.

### State Spaces

Each agent receives a unique observation vector that contains information about its position, the positions of other agents, and the ball. These observations are structured as continuous vector states.

```mermaid
graph LR
    subgraph "Soccer Environment State Spaces"
        State["State Observation"]
        
        State --> GState["Goalie State Vector"]
        State --> SState["Striker State Vector"]
        
        GState --> GPosVel["Position & Velocity"]
        GState --> GBallInfo["Ball Information"]
        GState --> GOtherAgents["Other Agents Information"]
        
        SState --> SPosVel["Position & Velocity"]
        SState --> SBallInfo["Ball Information"]
        SState --> SOtherAgents["Other Agents Information"]
    end
```

The exact state size for each agent type can be determined at runtime using the following code:

- Goalie state size: [p3_collab-compet/Soccer.ipynb:113-115]()
- Striker state size: [p3_collab-compet/Soccer.ipynb:116-118]()

### Action Spaces

Both agent types can perform continuous actions, but the action space sizes may differ:

| Agent Type | Action Space | Description |
|------------|--------------|-------------|
| Goalie     | Continuous   | Actions likely include movement and blocking behaviors |
| Striker    | Continuous   | Actions likely include movement and ball control behaviors |

The action space sizes can be queried programmatically as shown in the notebook:

- Goalie action size: [p3_collab-compet/Soccer.ipynb:107-108]()
- Striker action size: [p3_collab-compet/Soccer.ipynb:109-110]()

Sources: [p3_collab-compet/Soccer.ipynb:97-118]()

## Agent Interaction and Environment Dynamics

The Soccer environment represents a complex multi-agent scenario with both cooperative and competitive elements. The interaction flow in the environment follows the standard reinforcement learning loop, with some adaptations for the multi-agent setting.

```mermaid
sequenceDiagram
    participant G as "Goalie Agents"
    participant S as "Striker Agents"
    participant E as "Environment"
    
    E->>G: Initial State (g_states)
    E->>S: Initial State (s_states)
    
    loop Each Time Step
        G->>G: Select Actions (g_actions)
        S->>S: Select Actions (s_actions)
        
        G->>E: Submit Actions
        S->>E: Submit Actions
        
        E->>E: Update Environment
        
        E->>G: Next States (g_next_states)
        E->>S: Next States (s_next_states)
        
        E->>G: Rewards (g_rewards)
        E->>S: Rewards (s_rewards)
        
        E->>G: Done Signal
        E->>S: Done Signal
    end
```

### Reward Structure

The reward structure in the Soccer environment is designed to encourage appropriate behaviors for both goalie and striker agents:

- Goalies receive positive rewards for blocking shots and negative rewards for allowing goals
- Strikers receive positive rewards for scoring goals and may receive negative rewards for missing shots or losing possession

The exact reward calculations are handled internally by the Unity environment. The rewards can be accessed as shown in:
[p3_collab-compet/Soccer.ipynb:159-162]()

Sources: [p3_collab-compet/Soccer.ipynb:140-174]()

## Using the Environment

### Environment Setup

To use the Soccer environment, you first need to download the appropriate version for your operating system and properly initialize it:

```mermaid
graph TB
    subgraph "Soccer Environment Setup Process"
        Download["Download Environment"]
        Install["Install Dependencies"]
        Initialize["Initialize Environment"]
        Setup["Setup Brain Names"]
        
        Download --> Install
        Install --> Initialize
        Initialize --> Setup
        
        Setup --> GetGoalieBrain["Get Goalie Brain"]
        Setup --> GetStrikerBrain["Get Striker Brain"]
    end
```

The environment can be downloaded from the links provided in:
[p3_collab-compet/README.md:54-59]()

### Initializing the Environment

The environment is initialized using the UnityEnvironment class:

```python
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="path/to/Soccer_environment")
```

After initialization, you need to set up the brain names and access the brain objects:

```python
# Print the brain names
print(env.brain_names)

# Set the goalie brain
g_brain_name = env.brain_names[0]
g_brain = env.brains[g_brain_name]

# Set the striker brain
s_brain_name = env.brain_names[1]
s_brain = env.brains[s_brain_name]
```

Sources: [p3_collab-compet/Soccer.ipynb:24-79]()

### Interacting with the Environment

To interact with the environment, you follow these steps:

1. Reset the environment to get initial states
2. Select actions for both goalie and striker agents
3. Send actions to the environment
4. Receive next states, rewards, and done signals
5. Repeat until episode is complete

Example code for interacting with the environment is demonstrated in:
[p3_collab-compet/Soccer.ipynb:140-174]()

### Training Considerations

When training agents in this environment:

- Set `train_mode=True` when resetting the environment for training
- You'll likely need to implement a multi-agent reinforcement learning algorithm such as MADDPG (Multi-Agent Deep Deterministic Policy Gradient)
- Consider the challenge of balancing exploration vs. exploitation in a competitive multi-agent setting
- The environment is considered solved when your agents demonstrate effective soccer playing strategies

Sources: [p3_collab-compet/Soccer.ipynb:197-202]()

## Implementation Considerations

When implementing a solution for the Soccer environment, several factors should be considered:

1. **Algorithm Selection**: The complex multi-agent nature of this environment typically requires advanced algorithms like MADDPG or other multi-agent RL approaches
2. **Agent Architecture**: Different network architectures may be appropriate for goalie vs. striker agents due to their different roles
3. **Training Strategy**: Consider curriculum learning approaches, starting with simple behaviors before tackling the full complexity of the game
4. **Experience Replay**: Using shared or separate replay buffers for different agent types can impact learning
5. **Reward Shaping**: You may need to augment the environment's rewards with additional shaped rewards to guide learning

This environment represents an advanced challenge in multi-agent reinforcement learning, building on concepts explored in other environments within the repository.

Sources: [p3_collab-compet/README.md:49-52](), [p3_collab-compet/Soccer.ipynb:197-202]()

---

# Page: Finance Applications

# Finance Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finance/DRL.ipynb](finance/DRL.ipynb)
- [finance/syntheticChrissAlmgren.py](finance/syntheticChrissAlmgren.py)

</details>



## Purpose and Scope

This document details the application of Deep Reinforcement Learning (DRL) techniques to financial trading problems, specifically focusing on optimal execution of portfolio transactions. It demonstrates how reinforcement learning algorithms, particularly the Deep Deterministic Policy Gradient (DDPG) method, can be used to optimize trading strategies to minimize implementation shortfall when liquidating large volumes of shares. This page does not cover the fundamental concepts of reinforcement learning algorithms, which are covered in [Reinforcement Learning Algorithms](#2).

## Overview of Portfolio Optimization with Deep Reinforcement Learning

The financial application implemented in this repository demonstrates how to use DRL for optimizing the execution of large portfolio transactions. The primary goal is to minimize implementation shortfall (the difference between the ideal implementation of a trading strategy and the actual results) when liquidating a block of shares over a specified time period.

The implementation uses the Almgren and Chriss model as a benchmark and employs DDPG to learn optimal trading strategies.

```mermaid
flowchart TD
    subgraph "Portfolio Optimization with DRL"
        TradingProblem["Trading Problem: 
        Liquidate shares with minimal cost"]
        AC["Almgren-Chriss Model"]
        RL["Deep Reinforcement Learning Approach"]
        
        TradingProblem --> AC
        TradingProblem --> RL
        
        AC --> Benchmark["Benchmark Strategy"]
        RL --> OptimalPolicy["Learned Policy"]
        
        Benchmark --> Compare["Performance Comparison"]
        OptimalPolicy --> Compare
    end
```

Sources: [finance/DRL.ipynb:24-63]()

## The Almgren-Chriss Model for Optimal Liquidation

The Almgren-Chriss model provides a framework for optimizing trade execution by balancing the market impact costs with price risk. This model serves as both a benchmark and the basis for the simulation environment in our reinforcement learning approach.

Key components of the model include:
- Permanent impact: Long-term effect on stock price due to trading
- Temporary impact: Short-term price depression during execution
- Risk aversion parameter: Trader's sensitivity to price volatility
- Utility function: Combines expected cost and variance of cost

```mermaid
flowchart LR
    subgraph "Almgren-Chriss Model"
        E["Expected Cost E(x)"]
        V["Variance V(x)"]
        Lambda["Risk Aversion λ"]
        
        E --> Utility["Utility Function U(x) = E(x) + λV(x)"]
        V --> Utility
        Lambda --> Utility
        
        Utility --> OptimalTradingPath["Optimal Trading Path"]
    end
```

Sources: [finance/DRL.ipynb:108-113](), [finance/syntheticChrissAlmgren.py:222-259]()

## Reinforcement Learning Formulation

### State Representation

The state vector used to represent the environment at time t₍ₖ₎ consists of:
- Log-returns for the previous 6 time steps: `[rₖ₋₅, rₖ₋₄, rₖ₋₃, rₖ₋₂, rₖ₋₁, rₖ]`
- Normalized number of trades remaining: `mₖ = Nₖ/N`
- Normalized number of shares remaining: `iₖ = xₖ/X`

This 8-dimensional state vector captures the history of price movements and remaining inventory.

### Action Definition

The action represents the percentage of remaining shares to sell at the current time step. This approach ensures actions remain in the [0,1] range regardless of the total number of shares.

The number of shares to sell at time t₍ₖ₎ is calculated as:
```
nₖ = aₖ × xₖ
```
where aₖ is the action (percentage) and xₖ is the number of shares remaining.

### Reward Function

The reward function is derived from the utility function in the Almgren-Chriss model. At each time step, the reward is the normalized difference between consecutive utility values:

```
Rₜ = (U_t(x*_t) - U_{t+1}(x*_{t+1})) / U_t(x*_t)
```

This encourages the agent to follow a path that minimizes the implementation shortfall.

Sources: [finance/DRL.ipynb:70-119]()

## Implementation Architecture

The implementation consists of two main components: the simulation environment and the DDPG agent.

```mermaid
flowchart TD
    subgraph "Finance Application Architecture"
        subgraph "MarketEnvironment"
            ACModel["Almgren-Chriss Model"]
            PriceImpact["Price Impact Functions"]
            UtilityCalc["Utility Calculator"]
        end
        
        subgraph "DDPG Agent"
            Actor["Actor Network"]
            Critic["Critic Network"]
            ReplayBuffer["Experience Replay Buffer"]
            OUNoise["Ornstein-Uhlenbeck Noise"]
        end
        
        MarketEnvironment --> |"state"| DDPG
        DDPG --> |"action"| MarketEnvironment
        MarketEnvironment --> |"reward"| DDPG
        
        ACModel --> PriceImpact
        PriceImpact --> UtilityCalc
    end
```

Sources: [finance/DRL.ipynb:189-193](), [finance/syntheticChrissAlmgren.py:32-40]()

### Simulation Environment (MarketEnvironment)

The simulation environment is implemented in the `MarketEnvironment` class in [finance/syntheticChrissAlmgren.py](). It simulates a trading environment with the following features:

1. **Stock Price Dynamics**: Simulates stock prices following a discrete arithmetic random walk
2. **Market Impact**: Implements permanent and temporary market impact functions as defined in the Almgren-Chriss model
3. **State Management**: Tracks the remaining shares, time horizon, and historical log returns
4. **Reward Calculation**: Computes rewards based on the difference in utility functions

Key methods:
- `reset()`: Initializes the environment with given parameters
- `step(action)`: Executes the action and returns the new state, reward, done flag, and info
- `permanentImpact(sharesToSell)`: Calculates the permanent impact on the stock price
- `temporaryImpact(sharesToSell)`: Calculates the temporary impact on the stock price
- `compute_AC_utility(sharesToSell)`: Computes the utility function from the Almgren-Chriss model

```mermaid
classDiagram
    class MarketEnvironment {
        +reset(seed, liquid_time, num_trades, lamb)
        +start_transactions()
        +step(action)
        +permanentImpact(sharesToSell)
        +temporaryImpact(sharesToSell)
        +get_expected_shortfall(sharesToSell)
        +get_AC_expected_shortfall(sharesToSell)
        +get_AC_variance(sharesToSell)
        +compute_AC_utility(sharesToSell)
        +get_trade_list()
        +observation_space_dimension()
        +action_space_dimension()
        +stop_transactions()
    }
```

Sources: [finance/syntheticChrissAlmgren.py:32-287]()

### Configuration Parameters

The simulation environment uses two sets of parameters:

1. **Financial Parameters**: Define the characteristics of the financial market

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| ANNUAL_VOLAT | 0.12 | Annual volatility in stock price |
| BID_ASK_SP | 1/8 | Bid-ask spread |
| DAILY_TRADE_VOL | 5e6 | Average daily trading volume |
| TRAD_DAYS | 250 | Number of trading days in a year |
| DAILY_VOLAT | ANNUAL_VOLAT / √(TRAD_DAYS) | Daily volatility in stock price |
| STARTING_PRICE | 50 | Initial stock price per share |

2. **Almgren-Chriss Model Parameters**: Define the configuration for the optimal execution model

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| TOTAL_SHARES | 1,000,000 | Total number of shares to sell |
| LLAMBDA | 1e-6 | Trader's risk aversion |
| LIQUIDATION_TIME | 60 | Days to sell all shares |
| NUM_N | 60 | Number of trades |
| EPSILON | BID_ASK_SP / 2 | Fixed cost of selling |
| ETA | BID_ASK_SP / (0.01 * DAILY_TRADE_VOL) | Temporary price impact parameter |
| GAMMA | BID_ASK_SP / (0.1 * DAILY_TRADE_VOL) | Permanent price impact parameter |

Sources: [finance/syntheticChrissAlmgren.py:6-26]()

## Training Process

The training process involves using the DDPG algorithm to learn optimal trading strategies. The DDPG agent interacts with the `MarketEnvironment` to learn how to minimize implementation shortfall when liquidating a large block of shares.

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Env as "MarketEnvironment"
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    
    Env->>Env: start_transactions()
    
    loop For each trading step
        Agent->>Agent: Generate action using Actor
        Agent->>Env: Execute action (sell shares)
        Env->>Env: Update state (price, shares remaining)
        Env->>Env: Calculate reward (utility difference)
        Env->>Agent: Return (state, reward, done, info)
        Agent->>Agent: Store experience in replay buffer
        Agent->>Agent: Update Actor and Critic networks
    end
    
    Env->>Agent: Final implementation shortfall
```

The training loop:
1. Resets the environment at the beginning of each episode
2. For each step in the episode:
   - The agent generates an action using its actor network (with exploration noise)
   - The environment executes the action and returns the new state, reward, done flag, and info
   - The agent stores the experience in its replay buffer and updates its networks
3. After a fixed number of episodes, the agent learns an optimal policy for liquidating shares

Sources: [finance/DRL.ipynb:189-246]()

## Extending the Model

The repository provides a framework that can be extended in several ways:

1. **Custom Reward Functions**: Implement alternative reward functions to potentially achieve lower implementation shortfall than the Almgren-Chriss model
2. **Reward Timing**: Experiment with rewarding the agent at every step versus only at the end of an episode
3. **Price Dynamics**: Implement more realistic price dynamics, such as geometric Brownian motion
4. **Action Mapping**: Try different interpretations of the action, such as making it a function of the trading rate
5. **Additional Market Features**: Incorporate trading fees, market frictions, or other real-world dynamics

Sources: [finance/DRL.ipynb:253-269]()

## Technical Implementation Details

The finance application consists of the following key files:

1. **finance/DRL.ipynb**: Jupyter notebook demonstrating the application of DDPG to the optimal execution problem
2. **finance/syntheticChrissAlmgren.py**: Implementation of the market environment based on the Almgren-Chriss model
3. **finance/ddpg_agent.py** (referenced but not shown): Implementation of the DDPG agent
4. **finance/utils.py** (referenced but not shown): Utility functions for the simulation

The workflow for using this implementation is:
1. Configure the market environment parameters
2. Create instances of the environment and DDPG agent
3. Train the agent over multiple episodes
4. Evaluate the agent's performance against the Almgren-Chriss benchmark

Sources: [finance/DRL.ipynb:147-151](), [finance/DRL.ipynb:189-246]()

---

# Page: Portfolio Optimization

# Portfolio Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finance/DRL.ipynb](finance/DRL.ipynb)
- [finance/ddpg_agent.py](finance/ddpg_agent.py)
- [finance/model.py](finance/model.py)
- [finance/syntheticChrissAlmgren.py](finance/syntheticChrissAlmgren.py)

</details>



## Purpose and Scope

This document explains how Deep Reinforcement Learning (DRL) is used for optimal execution of portfolio transactions in the codebase. Specifically, it focuses on the implementation of the Deep Deterministic Policy Gradient (DDPG) algorithm to solve the optimal liquidation problem, where the goal is to sell a large block of shares while minimizing implementation shortfall.

## Introduction to Portfolio Execution Optimization

Portfolio execution optimization deals with the challenge of buying or selling large blocks of securities while minimizing market impact costs and execution risks. The implementation in this codebase focuses specifically on optimal liquidation - selling a large number of shares within a fixed time frame while maximizing profit.

The approach uses the Almgren-Chriss model as a framework and implements a Deep Reinforcement Learning solution using DDPG to learn optimal trading strategies.

Sources: [finance/DRL.ipynb:23-63]()

## Theoretical Framework

### Almgren-Chriss Model

The codebase implements the Almgren-Chriss framework for optimal trade execution. This model accounts for:

1. **Permanent price impact** - Lasting effect on asset price from trading
2. **Temporary price impact** - Transient effect that affects only the current trade
3. **Price volatility** - Random fluctuations in the price
4. **Risk aversion** - Trader's sensitivity to variance in execution cost

The model aims to find a trading trajectory that balances the expected cost of trading with the variance of that cost.

### Actor-Critic Methods

The implementation uses DDPG, an actor-critic algorithm that:

1. Works with continuous action spaces (ideal for trading quantities)
2. Uses a deterministic policy that directly maps states to actions
3. Combines value-based (Critic) and policy-based (Actor) methods

```mermaid
flowchart LR
    subgraph "DDPG Framework"
        State["State Input"] --> Actor["Actor Network"]
        Actor --> Action["Trading Action"]
        State --> Critic["Critic Network"]
        Action --> Critic
        Critic --> QValue["Q-Value"]
    end
```

Sources: [finance/DRL.ipynb:31-63](), [finance/ddpg_agent.py:22-132]()

## Modeling Optimal Execution as a Reinforcement Learning Problem

The optimal liquidation problem is formulated as a reinforcement learning problem with:

### State Representation

The state vector at time t_k includes:

- Log returns of the stock price for the previous 6 time steps
- Number of trades remaining normalized by total number of trades
- Number of shares remaining normalized by total number of shares

This 8-dimensional vector captures price trends and progress toward the liquidation goal.

### Action Representation

The action output from the DDPG agent represents the percentage of remaining shares to sell in the current step. This allows the model to work with normalized values between 0 and 1, regardless of the actual number of shares.

The number of shares to sell at time t_k is calculated as:
`n_k = a_k × x_k` where `x_k` is the number of shares remaining.

### Reward Function

The reward is designed to encourage minimizing the implementation shortfall. It uses the difference between consecutive utility functions normalized by the first utility:

`R_t = (U_t(x*_t) - U_{t+1}(x*_{t+1})) / U_t(x*_t)`

where `U_t(x*_t)` represents the utility function at time t with the optimal trading trajectory.

Sources: [finance/DRL.ipynb:69-119](), [finance/syntheticChrissAlmgren.py:187-191]()

## System Architecture

The portfolio optimization system consists of three main components that interact during training and execution:

```mermaid
flowchart TD
    subgraph "Portfolio Optimization System"
        Agent["DDPG Agent"] <--> Environment["Market Environment"]
        Environment --> Reward["Reward Calculation"]
        Reward --> Agent
        
        subgraph "Agent Components"
            ActorNet["Actor Network"] --> ActionSelection["Action Selection"]
            CriticNet["Critic Network"] --> ValueEstimation["Value Estimation"]
            ReplayBuffer["Replay Buffer"] --> LearningProcess["Learning Process"]
        end
        
        subgraph "Environment Components"
            ACModel["Almgren-Chriss Model"]
            PriceImpact["Price Impact Models"]
            PriceDynamics["Price Dynamics"]
        end
    end
```

### Key Classes and Their Relationships

```mermaid
classDiagram
    class Agent {
        +actor_local
        +actor_target
        +critic_local
        +critic_target
        +memory
        +noise
        +act()
        +step()
        +learn()
    }
    
    class MarketEnvironment {
        +reset()
        +step()
        +permanentImpact()
        +temporaryImpact()
        +compute_AC_utility()
    }
    
    class Actor {
        +forward()
    }
    
    class Critic {
        +forward()
    }
    
    class ReplayBuffer {
        +add()
        +sample()
    }
    
    class OUNoise {
        +sample()
        +reset()
    }
    
    Agent --> Actor : uses
    Agent --> Critic : uses
    Agent --> ReplayBuffer : stores experiences
    Agent --> OUNoise : exploration
    Agent -- MarketEnvironment : interacts with
```

Sources: [finance/ddpg_agent.py:22-191](), [finance/syntheticChrissAlmgren.py:32-288]()

## Implementation Details

### Market Environment

The `MarketEnvironment` class provides a simulated trading environment based on the Almgren-Chriss model. It includes:

1. **Financial Parameters**:
   - Annual volatility: 12%
   - Bid-ask spread: 1/8
   - Daily trading volume: 5 million shares

2. **Price Dynamics**:
   - Stock prices follow a discrete arithmetic random walk
   - Permanent market impact is proportional to trading rate
   - Temporary market impact is a combination of fixed cost and linear impact of trading rate

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| TOTAL_SHARES | Number of shares to sell | 1,000,000 |
| STARTING_PRICE | Initial price per share | $50 |
| LLAMBDA | Trader's risk aversion | 1e-6 |
| LIQUIDATION_TIME | Days to sell all shares | 60 |
| NUM_N | Number of trades | 60 |
| EPSILON | Fixed cost of selling | BID_ASK_SP/2 |
| ETA | Price impact parameter | BID_ASK_SP/(0.01*DAILY_TRADE_VOL) |
| GAMMA | Permanent impact constant | BID_ASK_SP/(0.1*DAILY_TRADE_VOL) |

The environment provides methods for:
- Calculating market impacts (`permanentImpact()`, `temporaryImpact()`)
- Computing utility functions (`compute_AC_utility()`)
- Handling the trading simulation logic (`step()`, `reset()`)

Sources: [finance/syntheticChrissAlmgren.py:6-287]()

### DDPG Agent Implementation

The `Agent` class implements the DDPG algorithm with:

1. **Neural Networks**:
   - Actor network: Maps states to actions
   - Critic network: Maps state-action pairs to Q-values
   - Local and target networks for both actor and critic

2. **Learning Components**:
   - Experience replay buffer: Stores and samples transitions
   - Ornstein-Uhlenbeck noise: Adds exploration noise to actions
   - Soft updates for target networks

| Hyperparameter | Description | Value |
|----------------|-------------|-------|
| BUFFER_SIZE | Replay buffer capacity | 10,000 |
| BATCH_SIZE | Training batch size | 128 |
| GAMMA | Discount factor | 0.99 |
| TAU | Soft update parameter | 0.001 |
| LR_ACTOR | Actor learning rate | 0.0001 |
| LR_CRITIC | Critic learning rate | 0.001 |

The agent's learning process follows these steps:
1. Store experience tuples (state, action, reward, next_state, done) in the replay buffer
2. Sample random batches of experiences from the buffer
3. Update the critic by minimizing the loss between expected and predicted Q-values
4. Update the actor using the deterministic policy gradient
5. Soft update the target networks

Sources: [finance/ddpg_agent.py:12-191]()

### Neural Network Architecture

The neural networks are implemented as feed-forward models:

1. **Actor Network**:
   - Input layer: Takes the 8-dimensional state vector
   - Two hidden layers with 24 and 48 units using ReLU activation
   - Output layer with tanh activation to constrain actions to [-1, 1]
   - Output is rescaled to [0, 1] during action selection

2. **Critic Network**:
   - First layer processes state vector through 24 units with ReLU
   - Action is concatenated with first hidden layer output
   - Second hidden layer has 48 units with ReLU
   - Output layer produces a single Q-value

Sources: [finance/model.py:12-74]()

## Training and Execution Flow

The training process involves these steps:

```mermaid
sequenceDiagram
    participant Agent as DDPG Agent
    participant Env as Market Environment
    
    Note over Agent,Env: Training Loop (N Episodes)
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    loop for each trading step
        Agent->>Agent: Select action (with exploration noise)
        Agent->>Env: Execute action (sell shares)
        Env->>Env: Update price with market impact
        Env->>Env: Calculate reward
        Env->>Agent: Return (next_state, reward, done, info)
        Agent->>Agent: Store experience in replay buffer
        Agent->>Agent: Sample batch and update networks
    end
    
    Note over Agent,Env: After training, evaluate performance
```

When training the DDPG agent, the system:
1. Initializes the market environment with financial parameters
2. Resets the environment for each episode
3. For each step in the episode:
   - Agent selects an action (percentage of shares to sell)
   - Environment executes the action and updates state
   - Agent stores experience and performs learning
4. Tracks implementation shortfall across episodes to monitor performance

Sources: [finance/DRL.ipynb:189-246]()

## Customization and Extensions

The codebase provides a foundation that can be extended in several ways:

1. **Reward Function Modifications**: Implement alternative reward formulations to improve performance

2. **Price Dynamics**: Replace the arithmetic random walk with more realistic models like geometric Brownian motion

3. **Action Space**: Modify how actions are interpreted or constrained

4. **Trading Costs**: Add realistic trading fees to the environment

5. **Environment Complexity**: Add book orders, network latencies, and other real-world trading dynamics

Sources: [finance/DRL.ipynb:253-269]()

## Conclusion

The portfolio optimization implementation demonstrates how Deep Reinforcement Learning can be applied to financial problems, specifically optimal execution. The DDPG algorithm learns to balance the immediate costs of trading (market impact) with the risk of future price movements, potentially outperforming traditional analytical solutions like the Almgren-Chriss model.

The modular design allows for experimentation with different parameters, reward functions, and environmental dynamics to tailor the solution to specific market conditions and trading objectives.

---

# Page: Setup and Resources

# Setup and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finance/text_images/nvidia.png](finance/text_images/nvidia.png)
- [finance/text_images/udacity.png](finance/text_images/udacity.png)

</details>



This document provides comprehensive instructions for setting up your environment to work with the Deep Reinforcement Learning repository, as well as an overview of available resources. It covers environment configuration, dependency installation, and key resources to help you navigate the codebase efficiently.

## 1. Environment Setup Overview

The Deep Reinforcement Learning repository requires a specific Python environment and several dependencies to function properly. The setup process involves creating a dedicated conda environment, installing OpenAI Gym, and configuring the repository dependencies.

```mermaid
flowchart TD
    subgraph "Environment Setup Process"
        Start["Start Setup"]
        Conda["Create conda environment\nwith Python 3.6"]
        Windows["Install Visual Studio\nBuild Tools (Windows Only)"]
        Gym["Install OpenAI Gym"]
        Clone["Clone Repository"]
        Install["Install Dependencies"]
        Kernel["Create IPython Kernel"]
        End["Setup Complete"]
        
        Start --> Conda
        Conda --> Windows
        Windows --> Gym
        Gym --> Clone
        Clone --> Install
        Install --> Kernel
        Kernel --> End
    end
```

Sources: [README.md:67-104]()

## 2. System Requirements

Before beginning the setup process, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Linux, macOS, or Windows |
| Python | Python 3.6 |
| Git | Latest version |
| Conda | Latest version of Anaconda or Miniconda |
| Disk Space | At least 3GB for dependencies and environments |

### 2.1. Windows-Specific Requirements

Windows users require additional components:

- "Build Tools for Visual Studio 2019" from the [Microsoft Visual Studio downloads site](https://visualstudio.microsoft.com/downloads/)
- The Windows C++ compiler for building certain dependencies

Sources: [README.md:84-85]()

## 3. Python Environment Setup

The repository requires Python 3.6 in a dedicated conda environment. Follow these steps to create and activate the environment:

### 3.1. Creating the Environment

```bash
# For Linux or macOS
conda create --name drlnd python=3.6
source activate drlnd

# For Windows
conda create --name drlnd python=3.6
activate drlnd
```

### 3.2. Setting Up an IPython Kernel

To use the environment with Jupyter notebooks, create an IPython kernel:

```bash
python -m ipykernel install --user --name drlnd --display-name "drlnd"
```

When running notebooks, select the "drlnd" kernel from the kernel dropdown menu.

```mermaid
flowchart LR
    subgraph "Python Environment Structure"
        Base["Base System"]
        Conda["Conda"]
        DRLEnv["drlnd Environment"]
        IPython["IPython Kernel"]
        Jupyter["Jupyter Notebook"]
        
        Base --> Conda
        Conda --> DRLEnv
        DRLEnv --> IPython
        IPython --> Jupyter
        
        subgraph "Dependencies"
            PyTorch["PyTorch 0.4"]
            Gym["OpenAI Gym"]
            Unity["Unity ML-Agents"]
            Custom["Custom Dependencies"]
            
            DRLEnv --- PyTorch
            DRLEnv --- Gym
            DRLEnv --- Unity
            DRLEnv --- Custom
        end
    end
```

Sources: [README.md:71-82](), [README.md:97-104]()

## 4. Installing Dependencies

The repository requires several dependencies including OpenAI Gym and the repository's custom Python package.

### 4.1. OpenAI Gym Installation

Install OpenAI Gym with the classic control and box2d environment groups:

```bash
# Minimal install of OpenAI Gym
pip install gym

# Install classic control environments
pip install gym[classic_control]

# Install box2d environments
pip install gym[box2d]
```

Sources: [README.md:86-88]()

### 4.2. Repository Dependencies

Clone the repository and install its dependencies:

```bash
git clone https://github.com/udacity/deep-reinforcement-learning.git
cd deep-reinforcement-learning/python
pip install .
```

This installs all required Python packages listed in the repository's setup files.

Sources: [README.md:90-95]()

## 5. Repository Structure

Understanding the repository's structure is important for navigating and using its contents effectively.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        Root["deep-reinforcement-learning"]
        Python["python/"]
        Tutorials["Tutorials"]
        Projects["Projects"]
        Resources["Resources"]
        
        Root --> Python
        Root --> Tutorials
        Root --> Projects
        Root --> Resources
        
        subgraph "Tutorials"
            DP["dynamic-programming/"]
            MC["monte-carlo/"]
            TD["temporal-difference/"]
            Disc["discretization/"]
            Tile["tile-coding/"]
            DQN["dqn/"]
            Hill["hill-climbing/"]
            CEM["cross-entropy/"]
            REINFORCE["reinforce/"]
            DDPG["ddpg-pendulum/ & ddpg-bipedal/"]
            Finance["finance/"]
        end
        
        subgraph "Projects"
            Taxi["lab-taxi/"]
            Nav["p1_navigation/"]
            Cont["p2_continuous-control/"]
            Collab["p3_collab-compet/"]
        end
        
        subgraph "Resources"
            Cheat["cheatsheet/"]
        end
        
        Tutorials --> DP
        Tutorials --> MC
        Tutorials --> TD
        Tutorials --> Disc
        Tutorials --> Tile
        Tutorials --> DQN
        Tutorials --> Hill
        Tutorials --> CEM
        Tutorials --> REINFORCE
        Tutorials --> DDPG
        Tutorials --> Finance
        
        Projects --> Taxi
        Projects --> Nav
        Projects --> Cont
        Projects --> Collab
        
        Resources --> Cheat
    end
```

Sources: [README.md:12-45]()

## 6. Tutorials and Algorithms

The repository contains tutorials for various reinforcement learning algorithms. Each tutorial is organized as a separate directory with Jupyter notebooks and supporting code.

| Tutorial | Algorithm | Environment | Directory |
|----------|-----------|-------------|-----------|
| Dynamic Programming | Policy Evaluation, Policy Iteration, Value Iteration | Frozen Lake | `dynamic-programming/` |
| Monte Carlo | Monte Carlo Prediction and Control | Blackjack | `monte-carlo/` |
| Temporal-Difference | Sarsa, Q-Learning, Expected Sarsa | Cliff Walking | `temporal-difference/` |
| Discretization | State Discretization | Mountain Car | `discretization/` |
| Tile Coding | Tile Coding | Acrobot | `tile-coding/` |
| Deep Q-Network | DQN | LunarLander | `dqn/` |
| Hill Climbing | Hill Climbing with Adaptive Noise | CartPole | `hill-climbing/` |
| Cross-Entropy Method | Cross-Entropy Method | MountainCarContinuous | `cross-entropy/` |
| REINFORCE | Monte Carlo Policy Gradients | CartPole | `reinforce/` |
| DDPG | Deep Deterministic Policy Gradients | Pendulum, BipedalWalker | `ddpg-pendulum/`, `ddpg-bipedal/` |
| Finance | DDPG for Portfolio Optimization | Custom Finance Environment | `finance/` |

Sources: [README.md:14-32]()

## 7. Projects

The repository includes projects that use Unity ML-Agents environments:

```mermaid
flowchart TD
    subgraph "Projects and Environments"
        Projects["Projects"]
        
        Taxi["lab-taxi/\nThe Taxi Problem"]
        Nav["p1_navigation/\nNavigation"]
        Cont["p2_continuous-control/\nContinuous Control"]
        Collab["p3_collab-compet/\nCollaboration and Competition"]
        
        Projects --> Taxi
        Projects --> Nav
        Projects --> Cont
        Projects --> Collab
        
        subgraph "Environments"
            TaxiEnv["OpenAI Gym\nTaxi-v3"]
            NavEnv["Unity ML-Agents\nBanana Collector"]
            ContEnv["Unity ML-Agents\nReacher & Crawler"]
            CollabEnv["Unity ML-Agents\nTennis & Soccer"]
            
            Taxi --- TaxiEnv
            Nav --- NavEnv
            Cont --- ContEnv
            Collab --- CollabEnv
        end
        
        subgraph "Algorithms Used"
            TaxiAlg["Q-Learning"]
            NavAlg["Deep Q-Network (DQN)"]
            ContAlg["DDPG & PPO"]
            CollabAlg["Multi-Agent DDPG"]
            
            Taxi -.-> TaxiAlg
            Nav -.-> NavAlg
            Cont -.-> ContAlg
            Collab -.-> CollabAlg
        end
    end
```

Sources: [README.md:34-41]()

### 7.1. Project Descriptions

| Project | Description | Environment | Directory |
|---------|-------------|-------------|-----------|
| The Taxi Problem | Train a taxi to pick up and drop off passengers | OpenAI Gym's Taxi-v3 | `lab-taxi/` |
| Navigation | Train an agent to collect yellow bananas while avoiding blue bananas | Unity ML-Agents Banana Collector | `p1_navigation/` |
| Continuous Control | Train robotic arms to reach target locations | Unity ML-Agents Reacher & Crawler | `p2_continuous-control/` |
| Collaboration and Competition | Train a pair of agents to play tennis | Unity ML-Agents Tennis & Soccer | `p3_collab-compet/` |

Sources: [README.md:38-41]()

## 8. Additional Resources

The repository provides additional resources to support your learning:

### 8.1. Reinforcement Learning Cheatsheet

A comprehensive cheatsheet is available at `cheatsheet/cheatsheet.pdf`, covering key reinforcement learning concepts and algorithms.

Sources: [README.md:45]()

### 8.2. OpenAI Gym Benchmarks

The repository includes implementations for various OpenAI Gym environments with benchmark results:

| Environment | Algorithm | Notes |
|-------------|-----------|-------|
| Acrobot-v1 | Tile Coding & Q-Learning | |
| Cartpole-v0 | Hill Climbing | Solved in 13 episodes |
| Cartpole-v0 | REINFORCE | Solved in 691 episodes |
| MountainCarContinuous-v0 | Cross-Entropy Method | Solved in 47 iterations |
| MountainCar-v0 | Uniform-Grid Discretization & Q-Learning | Solved in <50000 episodes |
| Pendulum-v0 | DDPG | |
| BipedalWalker-v2 | DDPG | |
| LunarLander-v2 | DQN | Solved in 1504 episodes |
| FrozenLake-v0 | Dynamic Programming | |
| Blackjack-v0 | Monte Carlo Methods | |
| CliffWalking-v0 | Temporal-Difference Methods | |

Sources: [README.md:47-65]()

## 9. Troubleshooting Common Issues

### 9.1. Environment Setup Issues

- **Conda Environment Creation Fails**: Ensure you have the latest version of Anaconda or Miniconda installed.
- **OpenAI Gym Installation Issues**: On Windows, ensure you have Microsoft Visual C++ Build Tools installed.
- **Package Dependency Conflicts**: Create a fresh environment and follow the installation steps in order.

### 9.2. Unity ML-Agents Issues

Unity ML-Agents environments require additional setup. If you encounter issues with Unity environments, consult the project-specific README files.

Sources: [README.md:84-85]()

## 10. Getting Started

After setting up your environment, you can begin working with the repository:

1. Start with the tutorials to understand the algorithms
2. Progress to the projects to apply the algorithms to more complex environments
3. Refer to the cheatsheet for quick reference

To run a Jupyter notebook:
```bash
jupyter notebook
```
Then select the "drlnd" kernel when opening a notebook.

Sources: [README.md:102-104]()