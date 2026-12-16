<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · page 2 Core Reinforcement Learning Algorithms · fetched 2026-11-13 -->

# Core Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This page provides an overview of the main categories of reinforcement learning algorithms implemented in this repository and how they relate to one another. It serves as a map to understand the progression from basic to advanced methods and their implementation patterns.

For detailed explanations of specific algorithms, please refer to their respective pages:
- For basic techniques such as Q-Learning and SARSA, see [Basic Value-Based Methods](#2.1)
- For Deep Q-Networks and their variants, see [Deep Q-Network (DQN) Family](#2.2)
- For policy optimization approaches, see [Policy-Based and Actor-Critic Methods](#2.3)
- For techniques that enhance exploration, see [Exploration Techniques](#3)

## Algorithm Categories

The reinforcement learning algorithms in this repository can be organized into several main categories based on their underlying principles:

### Algorithm Taxonomy

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"] --> ValueBased["Value-Based Methods"]
    RL --> PolicyBased["Policy-Based Methods"]
    RL --> ActorCritic["Actor-Critic Methods"]
    RL --> Exploration["Exploration Techniques"]
    
    ValueBased --> BasicValue["Basic Methods"]
    ValueBased --> AdvancedValue["Advanced Methods (DQN Family)"]
    
    BasicValue --> QL["Q-Learning"]
    BasicValue --> SARSA["SARSA"]
    BasicValue --> SARSALambda["SARSA-λ"]
    BasicValue --> DynaQ["Dyna-Q"]
    
    AdvancedValue --> DQN["Deep Q-Network"]
    AdvancedValue --> DoubleDQN["Double DQN"]
    AdvancedValue --> DuelingDQN["Dueling DQN"]
    AdvancedValue --> PrioritizedDQN["Prioritized Experience DQN"]
    
    PolicyBased --> PG["Policy Gradient"]
    PolicyBased --> PPO["Proximal Policy Optimization"]
    
    ActorCritic --> AC["Actor-Critic"]
    ActorCritic --> A3C["A3C"]
    ActorCritic --> DDPG["Deep Deterministic Policy Gradient"]
    
    Exploration --> Curiosity["Curiosity-Driven"]
    Exploration --> RND["Random Network Distillation"]
```

Sources: 
- [README.md:20-36]()

## Value-Based Methods

Value-based methods learn a value function that estimates the expected future reward for states (V-function) or state-action pairs (Q-function). The policy is then derived from these value estimates.

### Basic Methods

These algorithms use tabular representations for value functions and are suitable for small, discrete state and action spaces:

- **Q-Learning** (`contents/2_Q_Learning_maze`): Off-policy algorithm that directly approximates the optimal action-value function
- **SARSA** (`contents/3_Sarsa_maze`): On-policy algorithm that learns values based on the current policy's actions
- **SARSA-λ** (`contents/4_Sarsa_lambda_maze`): Extends SARSA with eligibility traces for credit assignment
- **Dyna-Q** (`contents/11_Dyna_Q`): Combines direct RL with planning using learned models

### Deep Q-Network (DQN) Family

These algorithms use neural networks to approximate value functions, allowing them to handle high-dimensional state spaces:

- **Deep Q-Network** (`contents/5_Deep_Q_Network`): Uses experience replay and target networks to stabilize learning
- **Double DQN** (`contents/5.1_Double_DQN`): Reduces overestimation bias by decoupling action selection and evaluation
- **Dueling DQN** (`contents/5.3_Dueling_DQN`): Uses a specialized architecture that separates state value and advantage functions
- **Prioritized Experience Replay DQN** (`contents/5.2_Prioritized_Replay_DQN`): Samples more important transitions more frequently

Sources:
- [README.md:22-28]()
- [README.md:44-60]()

## Policy-Based Methods

Policy-based methods directly optimize a parameterized policy without necessarily learning a value function. These methods excel at handling continuous action spaces and stochastic policies.

- **Policy Gradient** (`contents/7_Policy_gradient_softmax`): Uses gradient ascent to maximize expected rewards
- **Proximal Policy Optimization (PPO)** (`contents/12_Proximal_Policy_Optimization`): Constrains policy updates to improve stability and performance

Sources:
- [README.md:30-35]()
- [README.md:80-84]()

## Actor-Critic Methods

Actor-critic methods combine elements of both value-based and policy-based approaches, using a critic to estimate value functions and an actor to update the policy.

- **Actor-Critic** (`contents/8_Actor_Critic_Advantage`): Basic implementation with separate networks for policy and value function
- **Asynchronous Advantage Actor-Critic (A3C)** (`contents/10_A3C`): Parallel implementation that uses multiple workers to gather experience
- **Deep Deterministic Policy Gradient (DDPG)** (`contents/9_Deep_Deterministic_Policy_Gradient_DDPG`): Combines DQN and deterministic policy gradients for continuous control

Sources:
- [README.md:31-33]()
- [README.md:62-78]()

## Exploration Techniques

These methods address the exploration-exploitation dilemma by providing additional incentives for the agent to explore:

- **Curiosity-Driven Exploration** (`contents/Curiosity_Model`): Uses prediction errors as intrinsic rewards
- **Random Network Distillation** (`contents/Curiosity_Model/Random_Network_Distillation.py`): Provides intrinsic rewards based on state novelty

Sources:
- [README.md:36]()
- [README.md:86-90]()

## Algorithm Progression and Relationships

The repository implements a logical progression from basic to advanced algorithms, with each new method building upon previous techniques:

### Algorithm Evolution

```mermaid
graph LR
    Q["Q-Learning"] --> Sarsa["SARSA"]
    Sarsa --> SarsaLambda["SARSA-λ"]
    Q --> DynaQ["Dyna-Q"]
    Q --> DQN["Deep Q-Network"]
    DQN --> DoubleDQN["Double DQN"]
    DQN --> PrioritizedDQN["Prioritized Experience DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    
    PG["Policy Gradient"] --> AC["Actor-Critic"]
    AC --> A3C["A3C"]
    AC --> A3C_RNN["A3C with RNN"]
    AC --> DDPG["DDPG"]
    PG --> PPO["PPO"]
    PPO --> DPPO["Distributed PPO"]
    
    Exploration["Exploration Strategies"] --> Curiosity["Curiosity Model"]
    Curiosity --> RND["Random Network Distillation"]
```

Sources:
- [README.md:20-36]()

## Core Components and Data Flow

All reinforcement learning implementations in this repository share common components, though their specific implementations vary based on the algorithm type:

### Common RL Architecture

```mermaid
graph TD
    subgraph "Environment"
        State["State"] --> Action["Action"]
        Action --> Reward["Reward"]
        Reward --> NextState["Next State"]
        NextState --> State
    end
    
    subgraph "Agent"
        subgraph "Algorithm Components"
            Policy["Policy Network"]
            Value["Value Network"]
            Memory["Experience Memory"]
        end
        
        State --> Policy
        Policy --> Action
        
        State --> Value
        Action --> Value
        Reward --> Value
        NextState --> Value
        
        State --> Memory
        Action --> Memory
        Reward --> Memory
        NextState --> Memory
        
        Memory --> Policy
        Memory --> Value
    end
    
    subgraph "Exploration Mechanisms"
        EpsilonGreedy["Epsilon-Greedy"]
        NoiseInjection["Action Noise"]
        IntrinsicReward["Intrinsic Reward"]
    end
    
    EpsilonGreedy --> Action
    NoiseInjection --> Action
    IntrinsicReward --> Reward
```

Sources:
- Repository structure from diagrams

## Algorithm-Environment Compatibility

Different reinforcement learning algorithms are designed for specific types of environments and action spaces:

| Algorithm | Action Space | State Space | Example Environments |
|-----------|--------------|-------------|----------------------|
| Q-Learning, SARSA, SARSA-λ | Discrete | Discrete | Maze |
| DQN, Double DQN, Dueling DQN | Discrete | Continuous | CartPole |
| Policy Gradient | Both | Both | CartPole, Pendulum |
| A3C | Both | Both | CartPole, Pendulum |
| DDPG | Continuous | Continuous | Pendulum, BipedalWalker, RobotArm |
| PPO | Both | Both | BipedalWalker, Pendulum |

### Algorithm-Environment Mapping

```mermaid
graph LR
    subgraph "Algorithms"
        subgraph "Value-Based"
            QL["Q-Learning"]
            SARSA["SARSA"]
            SL["SARSA-λ"]
            DQN["DQN Family"]
        end
        
        subgraph "Policy-Based"
            PG["Policy Gradient"]
            PPO["PPO"]
        end
        
        subgraph "Actor-Critic"
            AC["Actor-Critic"]
            A3C["A3C"]
            DDPG["DDPG"]
        end
    end
    
    subgraph "Environments"
        subgraph "Discrete Actions"
            Maze["Maze"]
            CartPole["CartPole"]
        end
        
        subgraph "Continuous Actions"
            Pendulum["Pendulum"]
            BipedalWalker["BipedalWalker"]
            RobotArm["Robot Arm"]
            Car["2D Car"]
        end
    end
    
    QL --- Maze
    SARSA --- Maze
    SL --- Maze
    DQN --- CartPole
    
    PG --- CartPole
    PG --- Pendulum
    PPO --- Pendulum
    PPO --- BipedalWalker
    
    AC --- Pendulum
    A3C --- CartPole
    A3C --- Pendulum
    DDPG --- Pendulum
    DDPG --- BipedalWalker
    DDPG --- RobotArm
    DDPG --- Car
```

Sources:
- [README.md:37-41]()

## Key Implementation Patterns

The repository uses several consistent design patterns across different algorithm implementations:

### Neural Network Architectures

1. **Policy Networks**:
   - Used in policy-based and actor-critic methods
   - Output action probabilities for discrete actions or action values for continuous actions
   - Examples: Policy networks in PPO and the actor network in DDPG

2. **Value Networks**:
   - Used in value-based and actor-critic methods
   - Estimate expected returns for states or state-action pairs
   - Examples: Q-networks in DQN and the critic network in DDPG

### Training Stabilization Techniques

1. **Experience Replay**:
   - Stores transitions (state, action, reward, next state) in a buffer
   - Randomly samples transitions for training to break correlations
   - Used in DQN and its variants

2. **Target Networks**:
   - Maintains separate networks for action selection and evaluation
   - Updates target networks slowly to stabilize learning
   - Used in DQN, DDPG, and other deep RL methods

3. **Parallel Training**:
   - Uses multiple workers to collect experience in parallel
   - Shares learning across workers
   - Used in A3C and distributed PPO

### Code Structure for RL Algorithms

```mermaid
graph TD
    subgraph "Algorithm Implementation Structure"
        Main["Main Class"] --> Init["Initialize Networks"]
        Init --> Memory["Create Experience Memory"]
        Main --> Learn["Learning Methods"]
        Main --> Choose["Action Selection"]
        Main --> Store["Store Transitions"]
        Main --> Update["Update Networks"]
    end
    
    subgraph "Inheritance Pattern"
        BaseRL["Base RL Agent"] --> ValueBased["Value-Based Agent"]
        BaseRL --> PolicyBased["Policy-Based Agent"]
        BaseRL --> ActorCritic["Actor-Critic Agent"]
        
        ValueBased --> DQN["DQN Implementation"]
        ValueBased --> DoubleDQN["Double DQN Implementation"]
        
        PolicyBased --> PG["Policy Gradient Implementation"]
        PolicyBased --> PPO["PPO Implementation"]
        
        ActorCritic --> AC["Actor-Critic Implementation"]
        ActorCritic --> A3C["A3C Implementation"]
        ActorCritic --> DDPG["DDPG Implementation"]
    end
```

Sources:
- Repository structure from diagrams and README.md

## Algorithm Selection Guide

When selecting an algorithm for a specific problem, consider the following factors:

1. **Environment Characteristics**:
   - For discrete state/action spaces: Q-Learning, SARSA, DQN
   - For continuous action spaces: DDPG, PPO
   - For high-dimensional state spaces: DQN family, A3C, PPO

2. **Learning Stability**:
   - For more stable learning: SARSA (vs. Q-Learning), Double DQN (vs. DQN), PPO (vs. Policy Gradient)

3. **Sample Efficiency**:
   - For better sample efficiency: DQN with Prioritized Experience Replay, DDPG
   - For model-based planning: Dyna-Q

4. **Parallelization**:
   - For distributed training: A3C, Distributed PPO

5. **Exploration Challenges**:
   - For hard exploration problems: Curiosity-driven methods, Random Network Distillation

This guide helps determine which algorithm is most appropriate based on the specific requirements and constraints of the reinforcement learning task.

Sources:
- Repository structure and algorithm descriptions from README.md

---

