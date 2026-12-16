# Page: Introduction to Reinforcement Learning with TensorFlow

# Introduction to Reinforcement Learning with TensorFlow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This wiki page provides a comprehensive introduction to the purpose, structure, and core concepts of the Reinforcement Learning with TensorFlow repository. The repository contains educational implementations of various reinforcement learning algorithms, ranging from basic methods to advanced state-of-the-art approaches.

## Repository Purpose

The Reinforcement Learning with TensorFlow repository aims to provide clear, educational implementations of reinforcement learning algorithms using TensorFlow. It serves as a practical resource for learning, experimentation, and understanding reinforcement learning concepts through hands-on code examples.

The implementations focus on clarity and conceptual understanding rather than optimization for production use. For more specific information about individual algorithms, please refer to their dedicated wiki pages.

Sources: [README.md:10-12]()

## Core Reinforcement Learning Concepts

Reinforcement learning (RL) is a machine learning paradigm where an agent learns to make decisions by taking actions in an environment to maximize cumulative rewards. Understanding the following core components is essential to working with this repository:

### RL Components and Process Flow

```mermaid
graph TD
    subgraph "RL Process Flow"
        Agent["Agent"] --> Action["Action"]
        Action --> Environment["Environment"]
        Environment --> State["Next State"]
        Environment --> Reward["Reward"]
        State --> Agent
        Reward --> Agent
        
        Memory["Experience Memory"] --- Agent
        Agent --- Learn["Learning Algorithm"]
    end
```

- **Agent**: The decision-maker that interacts with the environment
- **Environment**: The world in which the agent operates
- **State**: Representation of the current situation
- **Action**: Choices that the agent can make
- **Reward**: Feedback signal indicating the quality of actions
- **Policy**: The strategy the agent follows to determine actions
- **Value Function**: Estimation of future rewards from states or state-action pairs
- **Model**: The agent's representation of how the environment works

The repository implements these concepts across various algorithms and environment types.

Sources: [README.md:43-84]()

## Repository Structure

The repository organizes implementations by algorithm type, with each major algorithm having its own directory in the `contents` folder:

```mermaid
graph TD
    RepoRoot["Reinforcement Learning with TensorFlow"] --> Contents["contents/"]
    RepoRoot --> Experiments["experiments/"]
    
    Contents --> BasicMethods["Basic Methods"]
    Contents --> DQNFamily["DQN Family"]
    Contents --> PolicyBasedMethods["Policy-Based Methods"]
    Contents --> ActorCriticMethods["Actor-Critic Methods"]
    Contents --> ExplorationMethods["Exploration Methods"]
    
    BasicMethods --> QL["2_Q_Learning_maze/"]
    BasicMethods --> Sarsa["3_Sarsa_maze/"]
    BasicMethods --> SarsaLambda["4_Sarsa_lambda_maze/"]
    BasicMethods --> DynaQ["11_Dyna_Q/"]
    
    DQNFamily --> DQN["5_Deep_Q_Network/"]
    DQNFamily --> DoubleDQN["5.1_Double_DQN/"]
    DQNFamily --> PrioritizedDQN["5.2_Prioritized_Replay_DQN/"]
    DQNFamily --> DuelingDQN["5.3_Dueling_DQN/"]
    
    PolicyBasedMethods --> PG["7_Policy_gradient_softmax/"]
    
    ActorCriticMethods --> AC["8_Actor_Critic_Advantage/"]
    ActorCriticMethods --> A3C["10_A3C/"]
    ActorCriticMethods --> DDPG["9_Deep_Deterministic_Policy_Gradient_DDPG/"]
    ActorCriticMethods --> PPO["12_Proximal_Policy_Optimization/"]
    
    ExplorationMethods --> Curiosity["Curiosity_Model/"]
    
    Experiments --> Car["2D_car/"]
    Experiments --> RobotArm["Robot_arm/"]
    Experiments --> BipedalWalker["Solve_BipedalWalker/"]
    Experiments --> LunarLander["Solve_LunarLander/"]
```

Sources: [README.md:18-41]()

## Algorithm Categories

The repository implements several categories of reinforcement learning algorithms:

### Value-Based Methods

Value-based methods learn the value of being in a given state or taking a specific action in a state. For more details on these methods, see [Basic Value-Based Methods](#2.1).

| Algorithm | Directory | Description |
|-----------|-----------|-------------|
| Q-Learning | contents/2_Q_Learning_maze/ | Simple tabular Q-learning in a maze environment |
| SARSA | contents/3_Sarsa_maze/ | On-policy TD learning algorithm |
| SARSA(λ) | contents/4_Sarsa_lambda_maze/ | SARSA with eligibility traces for faster learning |
| Dyna-Q | contents/11_Dyna_Q/ | Model-based RL that combines direct RL with planning |

### Deep Q-Network Family

The DQN family extends value-based methods with neural networks. For more details, see [Deep Q-Network (DQN) Family](#2.2).

| Algorithm | Directory | Description |
|-----------|-----------|-------------|
| DQN | contents/5_Deep_Q_Network/ | Basic deep Q-network implementation |
| Double DQN | contents/5.1_Double_DQN/ | Addresses overestimation bias in DQN |
| Prioritized Experience Replay DQN | contents/5.2_Prioritized_Replay_DQN/ | Prioritizes important transitions for learning |
| Dueling DQN | contents/5.3_Dueling_DQN/ | Separates value and advantage estimation |

### Policy-Based and Actor-Critic Methods

These methods directly learn the policy or combine policy and value learning. For more details, see [Policy-Based and Actor-Critic Methods](#2.3).

| Algorithm | Directory | Description |
|-----------|-----------|-------------|
| Policy Gradient | contents/7_Policy_gradient_softmax/ | Direct policy optimization using gradient ascent |
| Actor-Critic | contents/8_Actor_Critic_Advantage/ | Combines policy and value function learning |
| DDPG | contents/9_Deep_Deterministic_Policy_Gradient_DDPG/ | Actor-critic for continuous action spaces |
| A3C | contents/10_A3C/ | Asynchronous advantage actor-critic |
| PPO | contents/12_Proximal_Policy_Optimization/ | Policy optimization with a trust region constraint |

### Exploration Techniques

Advanced methods for better exploration. For more details, see [Exploration Techniques](#3).

| Algorithm | Directory | Description |
|-----------|-----------|-------------|
| Curiosity Model | contents/Curiosity_Model/ | Intrinsic motivation for better exploration |
| Random Network Distillation | contents/Curiosity_Model/Random_Network_Distillation.py | Exploration through prediction error |

Sources: [README.md:18-37]()

## Network Architectures

The repository implements various neural network architectures for different reinforcement learning algorithms:

### Deep Q-Network

```mermaid
graph LR
    Input["State Input"] --> ConvLayers["Convolutional Layers"]
    ConvLayers --> FC1["Fully Connected Layers"]
    FC1 --> QValues["Q-Values Output"]
```

### Double DQN

```mermaid
graph LR
    Input["State Input"] --> ConvLayers["Convolutional Layers"]
    ConvLayers --> FC1["Fully Connected Layers"]
    FC1 --> QValues["Q-Values Output"]
    
    subgraph "Target Network"
        InputTarget["State Input"] --> ConvLayersTarget["Convolutional Layers"]
        ConvLayersTarget --> FC1Target["Fully Connected Layers"]
        FC1Target --> QValuesTarget["Q-Values Output"]
    end
    
    QValues -. "Slow Update" .-> QValuesTarget
```

### Dueling DQN

```mermaid
graph LR
    Input["State Input"] --> ConvLayers["Convolutional Layers"]
    ConvLayers --> FC1["Shared Fully Connected Layer"]
    FC1 --> ValueStream["Value Stream"]
    FC1 --> AdvantageStream["Advantage Stream"]
    ValueStream --> Combine["Combine"]
    AdvantageStream --> Combine
    Combine --> QValues["Q-Values Output"]
```

### Actor-Critic

```mermaid
graph LR
    Input["State Input"] --> FeatureExtractor["Feature Extractor Layers"]
    FeatureExtractor --> ActorNetwork["Actor Network"]
    FeatureExtractor --> CriticNetwork["Critic Network"]
    ActorNetwork --> PolicyOutput["Policy Output"]
    CriticNetwork --> ValueOutput["Value Output"]
```

### DDPG

```mermaid
graph LR
    StateInput["State Input"] --> ActorNetwork["Actor Network"]
    StateInput --> CriticNetwork["Critic Network"]
    ActorNetwork --> Action["Action Output"]
    Action --> CriticNetwork
    CriticNetwork --> QValue["Q-Value Output"]
    
    subgraph "Target Networks"
        StateInputTarget["State Input"] --> ActorNetworkTarget["Target Actor Network"]
        StateInputTarget --> CriticNetworkTarget["Target Critic Network"]
        ActorNetworkTarget --> ActionTarget["Action Output"]
        ActionTarget --> CriticNetworkTarget
        CriticNetworkTarget --> QValueTarget["Q-Value Output"]
    end
    
    ActorNetwork -. "Soft Update" .-> ActorNetworkTarget
    CriticNetwork -. "Soft Update" .-> CriticNetworkTarget
```

### A3C

```mermaid
graph TD
    subgraph "Global Network"
        GlobalFeatures["Global Feature Extractor"]
        GlobalActor["Global Actor Network"]
        GlobalCritic["Global Critic Network"]
    end
    
    subgraph "Worker 1"
        Features1["Feature Extractor"] --> Actor1["Actor Network"]
        Features1 --> Critic1["Critic Network"]
        Actor1 --> GradientA1["Actor Gradients"]
        Critic1 --> GradientC1["Critic Gradients"]
        GradientA1 --> GlobalActor
        GradientC1 --> GlobalCritic
        GlobalActor -. "Copy Weights" .-> Actor1
        GlobalCritic -. "Copy Weights" .-> Critic1
    end
    
    subgraph "Worker 2"
        Features2["Feature Extractor"] --> Actor2["Actor Network"]
        Features2 --> Critic2["Critic Network"]
        Actor2 --> GradientA2["Actor Gradients"]
        Critic2 --> GradientC2["Critic Gradients"]
        GradientA2 --> GlobalActor
        GradientC2 --> GlobalCritic
        GlobalActor -. "Copy Weights" .-> Actor2
        GlobalCritic -. "Copy Weights" .-> Critic2
    end
```

### PPO

```mermaid
graph LR
    StateInput["State Input"] --> PolicyNetwork["Policy Network"]
    StateInput --> ValueNetwork["Value Network"]
    PolicyNetwork --> PolicyOutput["Policy Output"]
    ValueNetwork --> ValueOutput["Value Output"]
```

### Curiosity Model

```mermaid
graph LR
    StateInput["State Input"] --> FeatureExtractor["Feature Extractor"]
    NextStateInput["Next State Input"] --> FeatureExtractor
    FeatureExtractor --> ForwardModel["Forward Model"]
    FeatureExtractor --> InverseModel["Inverse Model"]
    ForwardModel --> PredictedNextState["Predicted Next State Features"]
    InverseModel --> PredictedAction["Predicted Action"]
    PredictedNextState --> IntrinsicReward["Intrinsic Reward"]
```

Sources: [README.md:43-90]()

## Environment Types

The implementations work with several types of environments:

### Maze Environments

Custom grid-based environments used primarily with tabular methods like Q-Learning and SARSA. These environments are simple but effective for demonstrating basic RL concepts.

### OpenAI Gym Environments

Standard benchmark environments with various complexity levels:

| Environment | Description | Used With |
|-------------|-------------|-----------|
| CartPole-v0 | Balance a pole on a cart | DQN, Policy Gradient, A3C |
| Pendulum-v0 | Swing up and balance an inverted pendulum | DDPG, Policy Gradient |
| BipedalWalker-v2 | Control a bipedal robot to walk | DDPG, PPO |

### Custom Environments

Custom environments for specific experiments:

| Environment | Description | Located In |
|-------------|-------------|------------|
| 2D Car | Simple 2D car navigation | experiments/2D_car/ |
| Robot Arm | Robot arm control task | experiments/Robot_arm/ |

For more details on environments, see [Environments](#4).

Sources: [README.md:37-41]()

## Common Implementation Patterns

The repository follows several design patterns across different algorithm implementations:

### Agent-Environment Interaction

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    loop Training
        Agent->>Environment: take_action(action)
        Environment->>Agent: next_state, reward, done
        Agent->>Agent: store_transition(state, action, reward, next_state)
        Agent->>Agent: learn()
    end
```

### Basic Training Loop

Most algorithms follow this basic training structure:

1. Initialize the environment and agent
2. For each episode:
   - Reset the environment and get initial state
   - For each step in the episode:
     - Select an action based on the current state
     - Take action and observe next state and reward
     - Store transition in memory
     - Update the agent (learn)
     - Move to the next state
3. Evaluate performance

### Model Architecture Patterns

Most neural network models follow these architectural patterns:

1. **Value Networks**: Map states to value estimates
2. **Policy Networks**: Map states to action probabilities or deterministic actions
3. **Actor-Critic**: Separate networks for policy (actor) and value function (critic)
4. **Target Networks**: Separate networks for stable learning in DQN variants and DDPG

### Experience Management

Different methods for storing and using experience:

1. **Replay Buffer**: Store and randomly sample transitions (used in DQN)
2. **Prioritized Replay**: Sample important transitions more frequently
3. **On-policy Learning**: Use only the most recent experiences (SARSA, vanilla Policy Gradient)
4. **Trajectory Collection**: Collect complete episodes before learning (PPO)

Sources: [README.md:43-84]()

## Getting Started

To work with the implementations in this repository, you'll need:

1. Python 3
2. TensorFlow
3. OpenAI Gym (for environments)
4. Additional dependencies specific to certain algorithms

The repository is designed as a learning resource, so each algorithm directory contains standalone implementations that can be run individually.

For specific algorithms, see the dedicated pages in this wiki:
- For basic value-based methods, see [Basic Value-Based Methods](#2.1)
- For DQN and its variants, see [Deep Q-Network (DQN) Family](#2.2)
- For policy-based and actor-critic methods, see [Policy-Based and Actor-Critic Methods](#2.3)
- For exploration techniques, see [Exploration Techniques](#3)

Sources: [README.md:14-16]()

## Algorithm Implementation Progression

The algorithms in the repository follow a logical progression, with more advanced methods building upon the foundations established by simpler ones:

```mermaid
graph TD
    QL["Q-Learning"] --> Sarsa["SARSA"]
    Sarsa --> SarsaLambda["SARSA-λ"]
    QL --> DynaQ["Dyna-Q"]
    QL --> DQN["Deep Q-Network"]
    DQN --> DoubleDQN["Double DQN"]
    DQN --> PrioritizedDQN["Prioritized Experience Replay"]
    DQN --> DuelingDQN["Dueling DQN"]
    
    PG["Policy Gradient"] --> AC["Actor-Critic"]
    AC --> A3C["A3C"]
    AC --> A3C_RNN["A3C with RNN"]
    AC --> DDPG["DDPG"]
    PG --> PPO["PPO"]
    PPO --> DPPO["Distributed PPO"]
    
    EM["Exploration Methods"] --> CM["Curiosity Model"]
    CM --> RND["Random Network Distillation"]
```

This progression reflects the historical development of reinforcement learning algorithms and provides a structured learning path for those new to the field.

Sources: [README.md:18-37]()

---

# Page: Core Reinforcement Learning Algorithms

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

# Page: Basic Value-Based Methods

# Basic Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/1_command_line_reinforcement_learning/treasure_on_right.py](contents/1_command_line_reinforcement_learning/treasure_on_right.py)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



Basic value-based methods form the foundation of reinforcement learning by estimating the value of state-action pairs to determine optimal policies. These algorithms learn a value function (typically a Q-function) through interaction with an environment. This page covers the fundamental value-based methods implemented in the repository, including Q-Learning, SARSA, SARSA(λ), and Dyna-Q.

For more advanced value-based methods using neural networks, see [Deep Q-Network Family](#2.2).

## Value-Based Methods Overview

Value-based reinforcement learning algorithms estimate how good it is for an agent to be in a particular state or to take specific actions. These methods maintain and update a table or function that maps state-action pairs to their expected future rewards.

```mermaid
graph TD
    subgraph "Core Components of Value-Based Methods"
        VF["Value Function (Q-table)"]
        TD["Temporal Difference Learning"]
        BE["Bellman Equation"]
        EE["Exploration-Exploitation Trade-off"]
        
        VF --- TD
        TD --- BE
        VF --- EE
    end
```

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py]()

## Q-Table: The Fundamental Data Structure

All basic value-based methods in this repository use a Q-table to store and update action values. The Q-table maps each state-action pair to its estimated value.

```mermaid
graph TD
    subgraph "Q-Table Structure"
        QT["Q-Table (DataFrame)"]
        S["States (rows)"]
        A["Actions (columns)"]
        V["Q-Values (cell contents)"]
        
        QT --> S
        QT --> A
        QT --> V
    end
```

In the codebase, Q-tables are implemented using pandas DataFrames:

```python
def build_q_table(n_states, actions):
    table = pd.DataFrame(
        np.zeros((n_states, len(actions))),  # Initialize with zeros
        columns=actions,                      # Action names as columns
    )
    return table
```

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py:25-32]()

## Basic Value-Based Algorithms

### Q-Learning

Q-Learning is an off-policy temporal difference algorithm that learns the optimal policy regardless of the agent's actions.

```mermaid
flowchart TD
    S["Current State S"] --> |"1. Choose action\nusing ε-greedy policy"| A["Action A"]
    A --> |"2. Execute action"| R["Receive reward R\nand next state S'"]
    R --> |"3. Update Q-value"| U["Q(S,A) += α[R + γ·max Q(S',a') - Q(S,A)]"]
    U --> |"4. Transition to next state"| S2["New State S'"]
    S2 --> |"Loop"| S
```

Key characteristics:
- **Off-policy**: Learns optimal Q-values independent of the policy being followed
- **Max operation**: Uses maximum future value in updates
- **Implementation**: Located in [contents/2_Q_Learning_maze/]()

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

### SARSA

SARSA (State-Action-Reward-State-Action) is an on-policy temporal difference learning algorithm.

```mermaid
flowchart TD
    S["Current State S\nCurrent Action A"] --> |"1. Execute action"| R["Receive reward R\nand next state S'"]
    R --> |"2. Choose next action\nusing ε-greedy policy"| A2["Next Action A'"]
    A2 --> |"3. Update Q-value"| U["Q(S,A) += α[R + γ·Q(S',A') - Q(S,A)]"]
    U --> |"4. Transition to\nnext state-action pair"| S2["New State S'\nNew Action A'"]
    S2 --> |"Loop"| S
```

Key characteristics:
- **On-policy**: Learns Q-values based on the actions actually taken
- **Next action**: Uses the Q-value of the actual next action in updates
- **Implementation**: Located in [contents/3_Sarsa_maze/]()

Sources: README.md

### SARSA(λ)

SARSA(λ) extends SARSA with eligibility traces, allowing credit assignment to earlier state-action pairs.

```mermaid
flowchart TD
    S["Current State S\nCurrent Action A"] --> |"1. Execute action"| R["Receive reward R\nand next state S'"]
    R --> |"2. Choose next action\nusing ε-greedy policy"| A2["Next Action A'"]
    A2 --> |"3. Calculate TD error"| D["δ = R + γ·Q(S',A') - Q(S,A)"]
    D --> |"4. Update eligibility trace"| E["E(S,A) += 1"]
    E --> |"5. Update all Q-values"| U["For all s,a:\nQ(s,a) += α·δ·E(s,a)"]
    U --> |"6. Decay all traces"| DE["For all s,a:\nE(s,a) *= γλ"]
    DE --> |"7. Transition to\nnext state-action pair"| S2["New State S'\nNew Action A'"]
    S2 --> |"Loop"| S
```

Key characteristics:
- **Eligibility traces**: Helps solve credit assignment problem across multiple steps
- **Faster learning**: Often learns more efficiently than regular SARSA
- **Lambda parameter**: Controls the balance between TD and Monte Carlo updates
- **Implementation**: Located in [contents/4_Sarsa_lambda_maze/]()

Sources: README.md

### Dyna-Q

Dyna-Q combines direct reinforcement learning with planning using a learned model of the environment.

```mermaid
flowchart TD
    S["Current State S"] --> |"1. Choose action\nusing ε-greedy policy"| A["Action A"]
    A --> |"2. Execute action"| R["Receive reward R\nand next state S'"]
    R --> |"3. Update Q-value\n(direct learning)"| U["Q(S,A) += α[R + γ·max Q(S',a') - Q(S,A)]"]
    U --> |"4. Update model\nwith experience"| M["Model: Store <S,A,R,S'>"]
    M --> |"5. Planning phase"| P["Sample n experiences from model\nand perform Q-learning updates"]
    P --> |"6. Transition to next state"| S2["New State S'"]
    S2 --> |"Loop"| S
```

Key characteristics:
- **Model-based**: Maintains a model of the environment (transition and reward functions)
- **Planning**: Uses the model to generate simulated experiences for additional learning
- **Efficiency**: More sample-efficient than model-free methods
- **Implementation**: Located in [contents/11_Dyna_Q/]()

Sources: README.md

## Implementation Structure

The value-based algorithms in this repository follow a common implementation pattern:

```mermaid
flowchart TD
    subgraph "Algorithm Implementation Structure"
        I["Initialize Q-table & parameters"] --> E["For each episode:"]
        E --> IS["Initialize state"]
        IS --> L["While not terminal:"]
        L --> CA["Choose action (ε-greedy)"]
        CA --> EA["Execute action & observe reward/next state"]
        EA --> UQ["Update Q-table (algorithm-specific)"]
        UQ --> NS["Move to next state"]
        NS --> CT{"Is terminal?"}
        CT -- "No" --> L
        CT -- "Yes" --> NE["Next episode"]
        NE --> E
    end
```

The example implementation in [contents/1_command_line_reinforcement_learning/treasure_on_right.py]() demonstrates this structure:

- **Initialize**: Build Q-table with zeros [lines 25-32]
- **Choose action**: Implement ε-greedy policy [lines 34-41]
- **Environment feedback**: Get next state and reward [lines 44-59]
- **Q-value update**: Implement temporal difference learning [lines 77-101]

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py]()

## Exploration-Exploitation Strategy

All value-based methods in this repository use an ε-greedy exploration strategy:

```python
def choose_action(state, q_table):
    state_actions = q_table.iloc[state, :]
    if (np.random.uniform() > EPSILON) or ((state_actions == 0).all()):
        action_name = np.random.choice(ACTIONS)  # explore
    else:
        action_name = state_actions.idxmax()     # exploit
    return action_name
```

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py:34-41]()

## Algorithm Comparison

| Algorithm | Update Rule | Policy Type | Key Feature | When to Use |
|-----------|-------------|-------------|-------------|-------------|
| Q-Learning | Q(s,a) ← Q(s,a) + α[r + γ max<sub>a'</sub> Q(s',a') - Q(s,a)] | Off-policy | Uses maximum future Q-value | General purpose, when optimal policy is desired |
| SARSA | Q(s,a) ← Q(s,a) + α[r + γ Q(s',a') - Q(s,a)] | On-policy | Uses actual next action's Q-value | When safer learning is needed |
| SARSA(λ) | Q(s,a) ← Q(s,a) + αδE(s,a) for all s,a | On-policy | Uses eligibility traces | When faster learning is needed |
| Dyna-Q | Direct learning + Model-based planning | Off-policy | Combines direct learning with planning | When real experiences are limited |

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py](), README.md

## Code-Environment Interaction

The relationship between agent, environment, and Q-table in the value-based methods:

```mermaid
graph TD
    subgraph "Agent"
        QT["Q-Table"]
        AS["Action Selection\n(choose_action)"]
        QL["Q-Learning Update\n(rl function)"]
    end
    
    subgraph "Environment"
        EF["Environment Feedback\n(get_env_feedback)"]
        VE["Visualization\n(update_env)"]
    end
    
    QT --> AS
    AS --> EF
    EF --> QL
    QL --> QT
    EF --> VE
```

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py]()

## Summary

Basic value-based methods provide the foundation for reinforcement learning by:

1. Maintaining estimates of expected returns for state-action pairs in a Q-table
2. Using temporal difference learning to update these estimates based on experience
3. Balancing exploration and exploitation to learn optimal policies

These methods serve as the building blocks for more advanced reinforcement learning algorithms. For deep learning based approaches that extend these concepts, see [Deep Q-Network Family](#2.2).

---

# Page: Q-Learning

# Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/1_command_line_reinforcement_learning/treasure_on_right.py](contents/1_command_line_reinforcement_learning/treasure_on_right.py)
- [contents/2_Q_Learning_maze/RL_brain.py](contents/2_Q_Learning_maze/RL_brain.py)
- [contents/2_Q_Learning_maze/maze_env.py](contents/2_Q_Learning_maze/maze_env.py)

</details>



## Purpose and Scope

This document describes the Q-Learning algorithm implementation in the Reinforcement Learning with TensorFlow repository. Q-Learning is a fundamental value-based reinforcement learning method that learns optimal action values (Q-values) for each state-action pair. This page focuses on the tabular Q-Learning implementation used primarily for discrete state and action spaces. For advanced value-based methods using neural networks, see [Deep Q-Network (DQN) Family](#2.2).

## Algorithm Overview

Q-Learning is an off-policy temporal difference learning algorithm that learns the value of actions in specific states without requiring a model of the environment. It maintains a table of Q-values for each state-action pair and updates these values based on observed rewards and estimated future returns.

```mermaid
flowchart TD
    S["State (s)"] --> A["Choose Action (a)"]
    A --> E["Execute Action in Environment"]
    E --> R["Get Reward (r)"]
    E --> NS["Observe Next State (s')"]
    R --> U["Update Q-Table:
    Q(s,a) ← Q(s,a) + α[r + γ·max_a'Q(s',a') - Q(s,a)]"]
    NS --> U
    U --> D{"Is s' terminal?"}
    D -->|"No"| S
    D -->|"Yes"| END["End Episode"]
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:33-40](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

### The Q-Learning Update Equation

The core of Q-Learning is the value update equation:

Q(s,a) ← Q(s,a) + α [r + γ · max<sub>a'</sub> Q(s',a') - Q(s,a)]

Where:
- Q(s,a) is the current Q-value for state s and action a
- α (alpha) is the learning rate
- r is the reward received
- γ (gamma) is the discount factor
- max<sub>a'</sub> Q(s',a') is the maximum Q-value for the next state s'
- [r + γ · max<sub>a'</sub> Q(s',a') - Q(s,a)] represents the temporal difference error

Sources: [contents/2_Q_Learning_maze/RL_brain.py:33-40](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:89-96]()

### Exploration vs. Exploitation

Q-Learning uses an epsilon-greedy strategy to balance exploration and exploitation:

```mermaid
flowchart TD
    Start --> Random["Generate random number"]
    Random --> Compare{"random < epsilon?"}
    Compare -->|"Yes (exploitation)"| Best["Choose action with highest Q-value 
    (break ties randomly)"]
    Compare -->|"No (exploration)"| Random_Action["Choose random action"]
    Best --> Execute["Execute chosen action"]
    Random_Action --> Execute
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:20-31](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:34-41]()

## Implementation Details

### Q-Table Structure

The Q-table is implemented as a pandas DataFrame with:
- Rows representing states
- Columns representing actions
- Cell values representing Q-values

```mermaid
graph TD
    subgraph "QLearningTable Class"
        init["__init__(actions, learning_rate, reward_decay, e_greedy)"]
        choose["choose_action(observation)"]
        learn["learn(s, a, r, s_)"]
        check["check_state_exist(state)"]
    end

    init --> choose
    choose --> learn
    learn --> check
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

### Key Components

The `QLearningTable` class implements:

1. **Initialization**: Sets up the Q-table and parameters
   ```python
   def __init__(self, actions, learning_rate=0.01, reward_decay=0.9, e_greedy=0.9):
       self.actions = actions  # Available actions list
       self.lr = learning_rate  # Alpha (learning rate)
       self.gamma = reward_decay  # Gamma (discount factor)
       self.epsilon = e_greedy  # Epsilon for exploration
       self.q_table = pd.DataFrame(columns=self.actions, dtype=np.float64)
   ```

2. **Action Selection**: Chooses actions using epsilon-greedy strategy
   ```python
   def choose_action(self, observation):
       # Choose best action with probability epsilon
       # Choose random action with probability (1-epsilon)
   ```

3. **Learning Process**: Updates Q-values based on experience
   ```python
   def learn(self, s, a, r, s_):
       # Update Q-value using the Q-learning formula
   ```

4. **State Management**: Dynamically adds new states to the Q-table
   ```python
   def check_state_exist(self, state):
       # Add new state to Q-table if not already present
   ```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

## Example Applications

### 1D Treasure Hunt

A simple one-dimensional environment where an agent must navigate to a treasure.

```mermaid
graph LR
    subgraph "1D Treasure Hunt Environment"
        S0["State 0"] --> S1["State 1"]
        S1 --> S2["State 2"]
        S2 --> S3["State 3"]
        S3 --> S4["State 4"]
        S4 --> S5["State 5 (Treasure)"]
    end
```

Key parameters:
- **States**: 6 positions along a line
- **Actions**: 'left', 'right'
- **Rewards**: 1 for reaching treasure, 0 otherwise
- **Learning parameters**: ε=0.9, α=0.1, γ=0.9

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py:16-22]()

### 2D Maze Navigation

A more complex environment where an agent navigates a 4x4 grid maze with obstacles.

```mermaid
graph TD
    subgraph "2D Maze Environment"
        direction TB
        A["Start (0,0)"] --"navigate"--> G["Goal (2,2)"]
        A --"avoid"--> H1["Hell (2,1)"]
        A --"avoid"--> H2["Hell (1,2)"]
    end
```

Key components:
- **States**: Coordinates in the maze (x, y)
- **Actions**: 'u' (up), 'd' (down), 'l' (left), 'r' (right)
- **Rewards**: 1 for reaching goal, -1 for hitting obstacles, 0 otherwise

Sources: [contents/2_Q_Learning_maze/maze_env.py:29-133]()

## Interaction Between Components

```mermaid
sequenceDiagram
    participant Agent as "QLearningTable (Agent)"
    participant Env as "Environment (Maze/1D World)"
    
    Agent->>Agent: Initialize Q-table
    loop For each episode
        Env->>Agent: Provide initial state s
        loop Until terminal state
            Agent->>Agent: choose_action(s) using ε-greedy
            Agent->>Env: Execute action a
            Env->>Agent: Return next state s', reward r, done
            Agent->>Agent: learn(s, a, r, s')
            Agent->>Agent: s = s'
        end
    end
    Agent->>Agent: Return learned Q-table
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

## Implementation Example

Here's how Q-Learning is implemented in the repository:

1. **Q-Table Initialization**:
   - Create empty pandas DataFrame with actions as columns
   - New states are added dynamically when encountered

2. **Action Selection (Epsilon-Greedy)**:
   - With probability ε, choose action with highest Q-value
   - With probability 1-ε, choose random action

3. **Q-Value Update**:
   - For non-terminal states: Q(s,a) += α * [r + γ * max<sub>a'</sub>Q(s',a') - Q(s,a)]
   - For terminal states: Q(s,a) += α * [r - Q(s,a)]

4. **Learning Loop**:
   - Initialize state
   - Choose action using epsilon-greedy
   - Take action, observe reward and next state
   - Update Q-value
   - Transition to next state
   - Repeat until terminal state

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

## Comparison with Other Value-Based Methods

Q-Learning is the foundation for more advanced algorithms in this repository:

```mermaid
graph TD
    QL["Q-Learning"] --> S["SARSA"]
    QL --> DQ["Dyna-Q"]
    S --> SL["SARSA-λ"]
    QL --> DQN["Deep Q-Network"]
    DQN --> DDQN["Double DQN"]
    DQN --> DuelDQN["Dueling DQN"]
    DQN --> PrioDQN["Prioritized Experience DQN"]
```

Key differences:
- **Q-Learning vs. SARSA**: Q-Learning is off-policy (learns optimal policy regardless of followed policy), while SARSA is on-policy (learns policy based on actual behavior).
- **Q-Learning vs. DQN**: Q-Learning uses a table for discrete state spaces, while DQN uses neural networks to approximate Q-values for continuous or high-dimensional state spaces.

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

## Key Parameters

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| Learning Rate (α) | Controls how much new information overrides old information | 0.01-0.1 | Higher values lead to faster learning but potential instability |
| Discount Factor (γ) | Determines importance of future rewards | 0.9-0.99 | Higher values emphasize long-term rewards |
| Exploration Rate (ε) | Controls exploration vs. exploitation | 0.9 (decreasing over time) | Higher values favor exploitation over exploration |

Sources: [contents/2_Q_Learning_maze/RL_brain.py:13-17](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:18-20]()

---

# Page: SARSA

# SARSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/3_Sarsa_maze/RL_brain.py](contents/3_Sarsa_maze/RL_brain.py)

</details>



SARSA (State-Action-Reward-State-Action) is an on-policy reinforcement learning algorithm that learns to make decisions by directly experiencing the environment. This page documents the SARSA implementation in the Reinforcement Learning with TensorFlow repository.

For information about Q-Learning, see [Q-Learning](#2.1.1). For SARSA with eligibility traces, see [SARSA(λ)](#2.1.3).

## Purpose

SARSA is designed to learn action-value functions from interaction with the environment. As an on-policy method, SARSA learns the value of the policy being followed, including exploratory actions. This contrasts with off-policy methods like Q-Learning, which learn about the optimal policy regardless of the actions being taken.

## Algorithm Overview

SARSA derives its name from the quintuple (S, A, R, S', A') that forms the core of the algorithm:
- S: Current state
- A: Current action
- R: Reward received
- S': Next state
- A': Next action

The key update rule for SARSA is:

```
Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]
```

Where:
- Q(s,a) is the estimated value of taking action a in state s
- α (alpha) is the learning rate
- r is the reward received
- γ (gamma) is the discount factor for future rewards
- s' is the next state
- a' is the next action (selected using the current policy)

### SARSA vs Q-Learning

SARSA differs from Q-Learning primarily in how it updates the Q-values:

```mermaid
graph TB
    subgraph "SARSA (On-Policy)"
        SA1["State (s)"] -->|"Action (a)"| SA2["Reward (r)"]
        SA2 --> SA3["Next State (s')"]
        SA3 -->|"Next Action (a')"| SA4["Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        QL1["State (s)"] -->|"Action (a)"| QL2["Reward (r)"]
        QL2 --> QL3["Next State (s')"]
        QL3 -->|"max Q(s',a')"| QL4["Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]"]
    end
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:49-77]()

## Implementation Details

In this repository, SARSA is implemented as the `SarsaTable` class in the `RL_brain.py` file, which inherits from a base `RL` class.

```mermaid
classDiagram
    RL <|-- SarsaTable
    RL <|-- QLearningTable
    
    class RL {
        +q_table : DataFrame
        +actions : list
        +lr : float
        +gamma : float
        +epsilon : float
        +__init__(action_space, learning_rate, reward_decay, e_greedy)
        +check_state_exist(state)
        +choose_action(observation)
        +learn(*args)
    }
    
    class SarsaTable {
        +__init__(actions, learning_rate, reward_decay, e_greedy)
        +learn(s, a, r, s_, a_)
    }
    
    class QLearningTable {
        +__init__(actions, learning_rate, reward_decay, e_greedy)
        +learn(s, a, r, s_)
    }
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:12-47](), [contents/3_Sarsa_maze/RL_brain.py:65-77]()

### Class Components

#### RL Base Class

The `RL` base class provides common functionality for reinforcement learning algorithms:

1. **Initialization**: Sets up the Q-table and learning parameters
   - `actions`: List of possible actions
   - `lr`: Learning rate (default: 0.01)
   - `gamma`: Reward decay/discount factor (default: 0.9)
   - `epsilon`: Exploration rate (default: 0.9)

2. **Q-Table**: Implemented as a pandas DataFrame with actions as columns and states as indices

3. **Action Selection**: The `choose_action` method implements ε-greedy policy:
   - With probability `epsilon`, choose the action with highest value
   - With probability `1-epsilon`, choose a random action

4. **State Management**: The `check_state_exist` method ensures new states are added to the Q-table

Sources: [contents/3_Sarsa_maze/RL_brain.py:12-46]()

#### SarsaTable Class

The `SarsaTable` class extends the `RL` class and implements the SARSA-specific functionality:

1. **Constructor**: Inherits from the `RL` base class
   ```python
   def __init__(self, actions, learning_rate=0.01, reward_decay=0.9, e_greedy=0.9):
       super(SarsaTable, self).__init__(actions, learning_rate, reward_decay, e_greedy)
   ```

2. **Learning Method**: Implements the SARSA update rule
   ```python
   def learn(self, s, a, r, s_, a_):
       self.check_state_exist(s_)
       q_predict = self.q_table.loc[s, a]
       if s_ != 'terminal':
           q_target = r + self.gamma * self.q_table.loc[s_, a_]  # next state is not terminal
       else:
           q_target = r  # next state is terminal
       self.q_table.loc[s, a] += self.lr * (q_target - q_predict)  # update
   ```

The key distinction from Q-Learning is that SARSA uses the actual next action (`a_`) selected by the policy, whereas Q-Learning would use the best possible next action.

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Algorithm Workflow

The SARSA algorithm follows this workflow:

```mermaid
graph TD
    Start["Initialize Q-table"] --> EpisodeLoop["For each episode:"]
    EpisodeLoop --> InitState["Initialize state s"]
    InitState --> ChooseA["Choose action a from s using policy (e.g., ε-greedy)"]
    ChooseA --> StepLoop["For each step of episode:"]
    StepLoop --> TakeA["Take action a, observe r, s'"]
    TakeA --> ChooseNextA["Choose a' from s' using policy"]
    ChooseNextA --> UpdateQ["Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    UpdateQ --> StateUpdate["s ← s', a ← a'"]
    StateUpdate --> StepLoop
    StateUpdate -- "if episode ends" --> EpisodeLoop
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Usage Example

To use the SARSA implementation in this repository, you typically follow these steps:

1. Initialize the SARSA agent:
   ```python
   sarsa = SarsaTable(actions=list(range(n_actions)))
   ```

2. In each episode:
   - Initialize the environment and get the starting state
   - Choose an action using the ε-greedy policy
   - For each step:
     - Take the action and get the reward and next state
     - Choose the next action using the same policy
     - Update the Q-values using the `learn` method
     - Update the current state and action

Here's a pseudocode example of the usage pattern:

```python
# Initialize SARSA agent
sarsa = SarsaTable(actions=list(range(n_actions)))

# Training loop
for episode in range(n_episodes):
    # Get initial state
    state = env.reset()
    
    # Choose action using epsilon-greedy
    action = sarsa.choose_action(str(state))
    
    while True:
        # Take action, observe next state and reward
        next_state, reward, done = env.step(action)
        
        # Choose next action using same policy
        next_action = sarsa.choose_action(str(next_state))
        
        # Learn from this transition
        sarsa.learn(str(state), action, reward, str(next_state), next_action)
        
        # Update state and action
        state = next_state
        action = next_action
        
        # Check if episode is done
        if done:
            break
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:32-43](), [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Key Characteristics

1. **On-policy Learning**: SARSA learns the value of the policy being followed, including exploratory actions.

2. **Safe Learning**: Because SARSA considers the actual next action (including exploratory ones), it tends to be more conservative and can avoid risky states during training.

3. **Q-table Implementation**: The current implementation uses a tabular method (pandas DataFrame) to store Q-values, which works well for environments with discrete state and action spaces.

4. **Exploration vs. Exploitation**: The implementation uses an ε-greedy policy to balance exploration (trying new actions) and exploitation (choosing the best-known action).

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Conclusion

SARSA is a fundamental on-policy reinforcement learning algorithm that learns by directly experiencing the environment. It tends to find safer policies compared to off-policy methods like Q-Learning, especially in environments where exploration might lead to negative outcomes.

The implementation in this repository provides a clean, educational example of SARSA that makes it easy to understand the core concepts of the algorithm.

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

---

# Page: SARSA(λ)

# SARSA(λ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/3_Sarsa_maze/maze_env.py](contents/3_Sarsa_maze/maze_env.py)
- [contents/4_Sarsa_lambda_maze/RL_brain.py](contents/4_Sarsa_lambda_maze/RL_brain.py)
- [contents/4_Sarsa_lambda_maze/maze_env.py](contents/4_Sarsa_lambda_maze/maze_env.py)

</details>



## Purpose and Scope

This document explains SARSA(λ) (SARSA Lambda), an extension of the SARSA algorithm that incorporates eligibility traces to improve learning efficiency. For information about the basic SARSA algorithm without eligibility traces, see [SARSA](#2.1.2).

## Introduction to SARSA(λ)

SARSA(λ) enhances the standard SARSA algorithm by adding eligibility traces, which help propagate rewards more efficiently through previously visited state-action pairs. This mechanism allows the agent to learn from past experiences, not just the most recent transition.

The "λ" (lambda) parameter controls the decay rate of the eligibility traces, determining how far back in time credit for rewards should be assigned.

```mermaid
graph LR
    SARSA["SARSA Algorithm"] --> SARSALambda["SARSA(λ) Algorithm"]
    Traces["Eligibility Traces"] --> SARSALambda
    SARSALambda -- "λ=0" --> SARSA
    SARSALambda -- "λ=1" --> MonteCarlo["Monte Carlo-like behavior"]
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:49-93]()

## Eligibility Traces Concept

Eligibility traces serve as a temporary record of recently visited state-action pairs and their eligibility for learning updates. When a reward is received, all state-action pairs with non-zero eligibility traces receive updates, with the magnitude proportional to their trace values.

Two main approaches for handling traces exist in SARSA(λ):

1. **Accumulating traces** - Increments traces for visited state-action pairs
2. **Replacing traces** - Sets traces to 1 for the current state-action pair, resetting others to 0

```mermaid
graph TD
    subgraph "Eligibility Trace Types"
        Accumulating["Accumulating Traces<br/>Method 1"] --> |"e(s,a) += 1"| Update
        Replacing["Replacing Traces<br/>Method 2"] --> |"e(s,:) = 0<br/>e(s,a) = 1"| Update
    end
    
    Update["Update Q-table<br/>Q += α * δ * e"] --> Decay["Decay Traces<br/>e *= γλ"]
    
    subgraph "Effects of λ Parameter"
        Lambda0["λ = 0<br/>(Only current state)"] 
        Lambda05["λ = 0.5<br/>(Medium look-back)"]
        Lambda1["λ = 1<br/>(Long credit assignment)"]
    end
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:79-93]()

## Implementation Details

In the repository, SARSA(λ) is implemented in the `SarsaLambdaTable` class, which inherits from the base `RL` class.

### Class Structure

```mermaid
classDiagram
    class RL {
        +actions
        +lr (learning rate)
        +gamma (reward decay)
        +epsilon (exploration rate)
        +q_table
        +check_state_exist(state)
        +choose_action(observation)
        +learn(*args)
    }
    
    class SarsaLambdaTable {
        +lambda_ (trace decay)
        +eligibility_trace
        +check_state_exist(state)
        +learn(s, a, r, s_, a_)
    }
    
    RL <|-- SarsaLambdaTable
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:12-94]()

### Key Components

The `SarsaLambdaTable` class has the following key components:

1. **Initialization**: Sets up the eligibility trace table with the same structure as the Q-table
   ```python
   self.lambda_ = trace_decay
   self.eligibility_trace = self.q_table.copy()
   ```

2. **State checking**: Ensures that both Q-table and eligibility trace are updated when new states are encountered

3. **Learning method**: Implements the SARSA(λ) update rule

### The Learning Process

The `learn` method in `SarsaLambdaTable` implements the core SARSA(λ) algorithm:

1. Calculate the TD error: `error = q_target - q_predict`
2. Update the eligibility trace for the current state-action pair
3. Update all Q-values based on the TD error and eligibility traces
4. Decay all eligibility traces by `gamma * lambda_`

```mermaid
flowchart TD
    A["Start: learn(s, a, r, s_, a_)"] --> B["Check if s_ exists in tables"]
    B --> C["Calculate TD error:<br/>δ = r + γ·Q(s_,a_) - Q(s,a)"]
    C --> D["Update eligibility trace for (s,a)"]
    D --> E["Update Q-table:<br/>Q += α·δ·e"]
    E --> F["Decay all traces:<br/>e *= γλ"]
    F --> G["End"]
    
    subgraph "Trace Update Methods"
        D1["Method 1 (Accumulating):<br/>e(s,a) += 1"]
        D2["Method 2 (Replacing):<br/>e(s,:) = 0<br/>e(s,a) = 1"]
    end
    
    D --> D1
    D --> D2
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:71-93]()

## Trace Update Methods

The implementation provides two methods for updating eligibility traces:

1. **Method 1 (Accumulating Traces)**:
   ```python
   self.eligibility_trace.loc[s, a] += 1
   ```
   This increments the trace value for the visited state-action pair, potentially allowing it to exceed 1.

2. **Method 2 (Replacing Traces)**:
   ```python
   self.eligibility_trace.loc[s, :] *= 0
   self.eligibility_trace.loc[s, a] = 1
   ```
   This sets the trace to 1 for the current action in the state and zeros out traces for other actions in the same state.

The implementation uses Method 2 by default (Method 1 is commented out).

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:80-87]()

## SARSA(λ) in the Maze Environment

SARSA(λ) is applied to the same maze environment used for the basic SARSA algorithm. The environment is a 4×4 grid with:
- A red rectangle representing the agent
- Black rectangles representing "hells" (reward = -1)
- A yellow circle representing "paradise" (reward = +1)
- All other states providing a reward of 0

```mermaid
graph TD
    subgraph "Maze Environment Interaction"
        Agent["Agent<br/>(SarsaLambdaTable)"] --> |"Choose action"| Env["Maze Environment"]
        Env --> |"s_, r, done"| Agent
        Agent --> |"Update Q-table<br/>and traces"| Agent
    end
    
    subgraph "4x4 Maze Layout"
        Start["Start (0,0)"] --- |"Path"| Goal["Goal (2,2)"]
        Obstacle1["Obstacle (2,1)"] 
        Obstacle2["Obstacle (1,2)"]
    end
```

Sources: [contents/4_Sarsa_lambda_maze/maze_env.py:1-136]()

## Advantages of SARSA(λ)

SARSA(λ) offers several advantages over standard SARSA:

1. **Faster learning**: By updating multiple state-action pairs per step, learning can be more efficient
2. **Bridging temporal gaps**: Helps propagate rewards through long sequences of actions
3. **Parameter flexibility**: Adjusting λ allows for a spectrum between TD learning (λ=0) and Monte Carlo methods (λ=1)

## Implementation Notes

- Both the Q-table and eligibility trace table are implemented using pandas DataFrames
- States are stored as indices in these tables
- The implementation checks for state existence before each update
- The algorithm follows the on-policy SARSA approach, selecting the next action a_ before learning

## Key Parameters

| Parameter | Description | Location in Code |
|-----------|-------------|------------------|
| learning_rate | Step size for Q-value updates | Constructor parameter (default: 0.01) |
| reward_decay (gamma) | Discount factor for future rewards | Constructor parameter (default: 0.9) |
| e_greedy (epsilon) | Exploration-exploitation balance | Constructor parameter (default: 0.9) |
| trace_decay (lambda) | Decay rate for eligibility traces | Constructor parameter (default: 0.9) |

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:51-56]()

## Data Flow in SARSA(λ)

```mermaid
sequenceDiagram
    participant Agent as "SarsaLambdaTable Agent"
    participant Environment as "Maze Environment"
    participant QTable as "Q-Table"
    participant ETrace as "Eligibility Trace"
    
    Agent->>Environment: Choose action a in state s
    Environment->>Agent: Return next state s_, reward r
    Agent->>Agent: Choose next action a_ for s_
    Agent->>QTable: Get Q(s,a) and Q(s_,a_)
    Agent->>Agent: Calculate TD error
    Agent->>ETrace: Update trace for (s,a)
    Agent->>QTable: Update all Q-values based on traces
    Agent->>ETrace: Decay all traces by γλ
    Agent->>Agent: s = s_, a = a_
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:71-93]()

## Relationship to Other Algorithms

SARSA(λ) sits within a family of temporal difference learning algorithms, with connections to both Q-Learning and standard SARSA. The λ parameter provides a spectrum of learning approaches:

- When λ = 0: Equivalent to standard SARSA (one-step updates)
- When λ = 1: Approaches Monte Carlo methods (full episode credit assignment)
- Intermediate λ values: Balance between immediate and long-term credit assignment

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:49-93]()

---

# Page: Dyna-Q

# Dyna-Q

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/11_Dyna_Q/RL_brain.py](contents/11_Dyna_Q/RL_brain.py)

</details>



## Purpose and Overview

This page documents the Dyna-Q algorithm implementation in the repository. Dyna-Q is a model-based reinforcement learning algorithm that combines direct learning from real experiences with planning from simulated experiences. Unlike basic value-based methods like [Q-Learning](#2.1.1) or [SARSA](#2.1.2), Dyna-Q enhances learning efficiency by leveraging a model of the environment to simulate additional experiences.

## Algorithm Concept

Dyna-Q extends Q-learning by adding a planning phase that uses a model of the environment to generate simulated experiences. This approach allows the agent to learn from both real and simulated experiences, often leading to faster convergence.

The algorithm follows these key steps:
1. Collect a real experience by interacting with the environment
2. Update the Q-table based on this real experience (direct RL)
3. Update the environment model with this real experience
4. Perform multiple planning steps by simulating experiences using the model and updating the Q-table accordingly

```mermaid
flowchart TD
    subgraph "Dyna-Q Algorithm"
        A["Choose action using\nε-greedy policy"] --> B["Execute action in\nreal environment"]
        B --> C["Observe reward and\nnext state"]
        C --> D["Update Q-table\n(Direct RL)"]
        D --> E["Update environment\nmodel"]
        E --> F["Perform n planning steps"]
        F --> A
        
        subgraph "Planning Loop"
            G["Sample state-action\nfrom model"] --> H["Get predicted reward\nand next state"]
            H --> I["Update Q-table using\nsimulated experience"]
            I --> J["Repeat n times"]
            J -.-> G
        end
        
        F --- G
    end
```

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

## Implementation Components

The Dyna-Q implementation consists of two main classes:

1. `QLearningTable`: Handles the standard Q-learning functionality
2. `EnvModel`: Stores and retrieves past experiences for planning

### Class Structure

```mermaid
classDiagram
    class QLearningTable {
        +DataFrame q_table
        +list actions
        +float lr
        +float gamma
        +float epsilon
        +choose_action(observation)
        +learn(s, a, r, s_)
        +check_state_exist(state)
    }
    
    class EnvModel {
        +DataFrame database
        +list actions
        +store_transition(s, a, r, s_)
        +sample_s_a()
        +get_r_s_(s, a)
    }
    
    QLearningTable -- EnvModel : uses for planning
```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-87]()

## QLearningTable Class

The `QLearningTable` class implements the standard Q-learning algorithm with an epsilon-greedy policy:

### Key Methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `__init__` | Initialize parameters | Sets learning rate, discount factor, exploration probability, and creates empty Q-table |
| `choose_action` | Select action using ε-greedy policy | With probability ε, chooses best action; otherwise chooses random action |
| `learn` | Update Q-value based on experience | Applies Q-learning update rule: Q(s,a) ← Q(s,a) + α[r + γ·max_a'Q(s',a') - Q(s,a)] |
| `check_state_exist` | Ensure state exists in Q-table | Adds new state to Q-table if not already present |

Sources: [contents/11_Dyna_Q/RL_brain.py:12-59]()

## EnvModel Class

The `EnvModel` class acts as a memory buffer that stores past experiences and enables the planning phase of Dyna-Q by allowing the agent to sample from these experiences:

```mermaid
flowchart LR
    subgraph "EnvModel"
        A["store_transition(s, a, r, s_)"] --> B["database\n(Pandas DataFrame)"]
        B --> C["sample_s_a()"]
        B --> D["get_r_s_(s, a)"]
        C --> E["Random state-action pair"]
        D --> F["Reward and next state"]
    end
```

### Key Methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `__init__` | Initialize database | Creates empty DataFrame to store transitions |
| `store_transition` | Record experience | Stores (reward, next_state) for a given (state, action) in the database |
| `sample_s_a` | Sample experience | Randomly selects a state-action pair from stored experiences |
| `get_r_s_` | Retrieve outcome | Returns reward and next state for a given state-action pair |

Sources: [contents/11_Dyna_Q/RL_brain.py:62-87]()

## Data Flow and Execution

The Dyna-Q algorithm integrates direct learning and planning through the following data flow:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant QL as "QLearningTable"
    participant EM as "EnvModel"
    participant Env as "Environment"
    
    note over Agent,Env: Direct Learning Phase
    Agent->>QL: Get action for current state
    QL-->>Agent: Action (from choose_action)
    Agent->>Env: Execute action
    Env-->>Agent: Reward, next state
    Agent->>QL: learn(state, action, reward, next_state)
    Agent->>EM: store_transition(state, action, reward, next_state)
    
    note over Agent,EM: Planning Phase
    loop n times
        Agent->>EM: sample_s_a()
        EM-->>Agent: sampled state, action
        Agent->>EM: get_r_s_(state, action)
        EM-->>Agent: reward, next_state
        Agent->>QL: learn(state, action, reward, next_state)
    end
```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-87]()

## Implementation Details

### Environment Model Implementation

The environment model in this implementation is a simple memory buffer that stores past transitions rather than a predictive model that generalizes to unseen states. The comment in the code explains this approach:

```
"the simplest case is to think about the model is a memory which has all past transition information"
```

Each transition is stored in a pandas DataFrame where:
- Rows represent states
- Columns represent actions
- Cell values contain tuples of (reward, next_state)

Sources: [contents/11_Dyna_Q/RL_brain.py:62-87]()

### Q-Learning Implementation

The Q-learning component follows the standard algorithm with these specifics:

1. Q-values are stored in a pandas DataFrame
2. Action selection uses epsilon-greedy with random tie-breaking:
   ```python
   state_action = state_action.reindex(np.random.permutation(state_action.index))
   ```
3. Q-value updates follow the standard formula:
   ```python
   self.q_table.loc[s, a] += self.lr * (q_target - q_predict)
   ```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-59]()

## Differences from Standard Q-Learning

Dyna-Q enhances standard Q-learning in several important ways:

| Feature | Q-Learning | Dyna-Q |
|---------|------------|--------|
| Experience Source | Real environment only | Real environment + simulated experiences |
| Model Usage | No model | Maintains a model of environment transitions |
| Learning Updates | One update per real step | One update from real experience + n updates from simulated experiences |
| Sample Efficiency | Lower | Higher (learns more from each real experience) |
| Computational Cost | Lower | Higher (additional planning computations) |

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

## Practical Considerations

When using the Dyna-Q implementation, consider the following:

1. The number of planning steps determines the balance between:
   - Additional learning from simulated experiences
   - Computational cost

2. The environment model quality affects planning effectiveness:
   - In this implementation, the model is perfect for visited state-action pairs
   - No generalization to unseen states (only replays past experiences)

3. Early in learning, the model has few experiences to sample from, making planning less effective

4. As learning progresses and more experiences are collected, planning becomes more valuable

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

---

# Page: Deep Q-Network (DQN) Family

# Deep Q-Network (DQN) Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/5_Deep_Q_Network/maze_env.py](contents/5_Deep_Q_Network/maze_env.py)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



## Purpose and Scope

This page provides an overview of the Deep Q-Network (DQN) family of algorithms implemented in this repository. The DQN family represents a significant advancement in reinforcement learning by combining traditional Q-learning with deep neural networks to handle complex state spaces. This page covers the core DQN architecture and its three major variants: Double DQN, Dueling DQN, and Prioritized Experience Replay DQN. For detailed information about each specific implementation, see their dedicated wiki pages ([Basic DQN](#2.2.1), [Double DQN](#2.2.2), [Dueling DQN](#2.2.3), and [Prioritized Experience Replay DQN](#2.2.4)).

Sources: README.md:24-29

## Core Principles of Deep Q-Networks

Deep Q-Networks fundamentally extend the Q-learning algorithm (covered in [Basic Value-Based Methods](#2.1)) by using neural networks to approximate the Q-value function. This approach addresses the limitations of traditional Q-learning, which struggles with high-dimensional state spaces.

### Key Innovations in DQN

DQN introduces two critical techniques that enable stable learning with neural networks:

1. **Experience Replay Memory**: Stores agent experiences (state, action, reward, next state) and samples them randomly for training, breaking correlations between consecutive training samples.

2. **Target Network**: Uses a separate network for generating target Q-values, which is periodically updated to match the primary network, reducing the moving target problem.

#### DQN Algorithm Workflow

```mermaid
flowchart TD
    subgraph "DQN Algorithm"
        direction LR
        A["Initialize Q-network with random weights"] --> B
        B["Initialize target network with same weights"] --> C
        C["Initialize replay memory buffer"] --> D
        D["Observe state s"] --> E
        E["With probability ε select random action<br/>otherwise select a = argmax Q(s,a)"] --> F
        F["Execute action a<br/>Observe reward r and next state s'"] --> G
        G["Store experience (s,a,r,s') in replay memory"] --> H
        H["Sample random batch of experiences<br/>from replay memory"] --> I
        I["Calculate target values:<br/>y = r + γ max Q'(s',a')"] --> J
        J["Update Q-network by minimizing<br/>(y - Q(s,a))²"] --> K
        K["Periodically update target network<br/>Q' ← Q"] --> L
        L["s ← s'"] --> E
    end
```

Sources: README.md:44-48

## DQN Implementation Structure

The repository implements the core DQN algorithm and its variants with a consistent structure:

```mermaid
classDiagram
    class DeepQNetwork {
        +__init__(parameters)
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
        -_build_net()
        +sess
        +memory
        +epsilon
    }
    
    class DoubleDQN {
        +__init__(parameters)
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
        -_build_net()
        +q_target
        +q_eval
        +sess
        +memory
    }
    
    class DuelingDQN {
        +__init__(parameters)
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
        -_build_net()
        +value_stream
        +advantage_stream
        +sess
        +memory
    }
    
    class PrioritizedReplayDQN {
        +__init__(parameters)
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
        -_build_net()
        +priority_memory
        +sess
    }
    
    DeepQNetwork <|-- DoubleDQN
    DeepQNetwork <|-- DuelingDQN
    DeepQNetwork <|-- PrioritizedReplayDQN
```

Sources: README.md:24-29, README.md:49-60

## DQN Variants

The repository implements three key improvements to the basic DQN algorithm, each addressing specific limitations of the original approach.

### Comparison of DQN Variants

| Variant | Key Innovation | Problem Addressed | Implementation Path |
|---------|---------------|-------------------|---------------------|
| Basic DQN | Experience replay + target network | High-dimensional spaces | contents/5_Deep_Q_Network |
| Double DQN | Decoupled action selection and evaluation | Overestimation bias | contents/5.1_Double_DQN |
| Dueling DQN | Separate state value and action advantage | Better policy evaluation | contents/5.3_Dueling_DQN |
| Prioritized Experience Replay | Non-uniform sampling from replay buffer | Learning efficiency | contents/5.2_Prioritized_Replay_DQN |

Sources: README.md:24-29

### Double DQN

Double DQN addresses the overestimation bias in traditional DQN by using two separate networks for action selection and action evaluation.

```mermaid
flowchart LR
    subgraph "Basic DQN (Overestimation)"
        direction TB
        A1["Current State s"] --> B1["Q-Network"]
        B1 --> C1["max Q(s',a')"]
        C1 --> D1["Target = r + γ max Q(s',a')"]
    end
    
    subgraph "Double DQN (Reduced Bias)"
        direction TB
        A2["Current State s"] --> B2["Q-Network"]
        A2 --> C2["Target Network"]
        B2 --> D2["argmax Q(s',a')"]
        D2 --> E2["Select Action a*"]
        E2 --> F2["Q'(s',a*)"]
        C2 --> F2
        F2 --> G2["Target = r + γ Q'(s',a*)"]
    end
```

Sources: README.md:50-54

### Dueling DQN

Dueling DQN splits the Q-value estimation into two streams: state value and action advantage, enabling better policy evaluation especially for states where actions don't affect the outcome much.

```mermaid
flowchart LR
    subgraph "Standard DQN Architecture"
        A1["Input Layer<br/>(State)"] --> B1["Hidden Layers"]
        B1 --> C1["Output Layer<br/>(Q-values for each action)"]
    end
    
    subgraph "Dueling DQN Architecture"
        A2["Input Layer<br/>(State)"] --> B2["Hidden Layers"]
        B2 --> C2["Value Stream"]
        B2 --> D2["Advantage Stream"]
        C2 --> E2["V(s)<br/>(State Value)"]
        D2 --> F2["A(s,a)<br/>(Action Advantage)"]
        E2 --> G2["Q(s,a) = V(s) + A(s,a) - mean(A(s,·))"]
        F2 --> G2
    end
```

Sources: README.md:56-60

### Prioritized Experience Replay

Prioritized Experience Replay improves learning efficiency by sampling important transitions more frequently based on their TD-error, rather than sampling uniformly from the replay buffer.

```mermaid
flowchart TD
    A["Experience (s,a,r,s')"] --> B["Calculate TD-error<br/>|r + γ max Q(s',a') - Q(s,a)|"]
    B --> C["Store in Prioritized Replay Buffer<br/>with priority proportional to TD-error"]
    C --> D["Sample batch with probability<br/>proportional to priority"]
    D --> E["Calculate importance sampling weights<br/>to correct bias"]
    E --> F["Update Q-network with<br/>weighted loss"]
    F --> G["Update priorities in buffer<br/>with new TD-errors"]
```

Sources: README.md:28

## Environment Integration

The repository uses various environments to test DQN algorithms, including custom maze environments and OpenAI Gym environments.

### Maze Environment

The maze environment provides a grid-based world for the agent to navigate, with obstacles (hell), a goal (oval), and the agent (red rectangle). This simple environment is used to demonstrate the capabilities of the DQN algorithms.

```mermaid
classDiagram
    class Maze {
        +__init__()
        +_build_maze()
        +reset()
        +step(action)
        +render()
        +action_space
        +n_actions
        +n_features
        +canvas
    }
```

Sources: contents/5_Deep_Q_Network/maze_env.py:27-130

## Performance Comparison

The different DQN variants show varying performance on the same tasks, with each improvement addressing specific weaknesses of the original algorithm.

| Algorithm | Stability | Sample Efficiency | Learning Speed | Implementation Complexity |
|-----------|-----------|-------------------|----------------|---------------------------|
| Basic DQN | Moderate | Low | Moderate | Low |
| Double DQN | Higher | Low | Moderate | Low |
| Dueling DQN | Higher | Moderate | Higher | Moderate |
| Prioritized Replay DQN | Higher | Higher | Higher | Higher |

Sources: README.md:44-60

## Common Implementation Patterns

All DQN variants in this repository follow a similar implementation pattern:

1. **Network Initialization**: Setup of neural networks, target networks, and hyperparameters
2. **Experience Storage**: Methods to collect and store agent experiences 
3. **Action Selection**: Exploration-exploitation strategy using epsilon-greedy policy
4. **Learning Process**: Batch sampling and network updates using gradient descent

The implementation uses TensorFlow for building and training the neural networks that approximate the Q-function.

Sources: README.md:44-60

## Conclusion

The DQN family represents a significant advancement in deep reinforcement learning by enabling value-based methods to work with complex, high-dimensional state spaces. Each variant improves upon the basic DQN algorithm by addressing specific limitations:

- **Double DQN** reduces value overestimation
- **Dueling DQN** improves policy evaluation by decoupling state values from action advantages
- **Prioritized Experience Replay** enhances sample efficiency by focusing on important transitions

These algorithms form a foundation for more advanced reinforcement learning methods and demonstrate key principles like function approximation, experience replay, and target networks that are widely used in modern reinforcement learning.

Sources: README.md:24-29, README.md:44-60

---

# Page: Basic DQN

# Basic DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5_Deep_Q_Network/maze_env.py](contents/5_Deep_Q_Network/maze_env.py)
- [contents/6_OpenAI_gym/RL_brain.py](contents/6_OpenAI_gym/RL_brain.py)

</details>



This page documents the basic Deep Q-Network (DQN) implementation in the repository. DQN is a fundamental value-based reinforcement learning algorithm that uses neural networks to approximate the Q-value function, allowing it to handle high-dimensional state spaces that would be infeasible with traditional tabular methods.

For information about advanced variants of DQN, see [Double DQN](#2.2.2), [Dueling DQN](#2.2.3), and [Prioritized Experience Replay DQN](#2.2.4).

## Algorithm Overview

DQN combines Q-learning with deep neural networks to learn an optimal policy. The algorithm addresses two major challenges in reinforcement learning:

1. **Function approximation**: Using neural networks to estimate Q-values instead of maintaining a table
2. **Training stability**: Using experience replay and a target network to stabilize learning

```mermaid
flowchart TB
    subgraph "DQN Algorithm Flow"
        Start("Initialize networks and\nmemory buffer") --> Loop("For each episode")
        Loop --> Observe("Observe initial state s")
        Observe --> ActionLoop("For each step in episode")
        ActionLoop --> SelectAction("Select action a using ε-greedy policy")
        SelectAction --> ExecuteAction("Execute action a in environment")
        ExecuteAction --> Observe2("Observe reward r and new state s'")
        Observe2 --> Store("Store transition (s,a,r,s') in memory")
        Store --> Sample("Sample random batch from memory")
        Sample --> CalculateTarget("Calculate target Q-values using target network")
        CalculateTarget --> UpdateEval("Update evaluation network")
        UpdateEval --> UpdateTarget("Periodically update target network")
        UpdateTarget --> NextStep("s = s'")
        NextStep --> CheckEpisodeEnd{{"Episode\nended?"}}
        CheckEpisodeEnd --> |"No"| ActionLoop
        CheckEpisodeEnd --> |"Yes"| Loop
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py]()

## Implementation Architecture

The implementation consists of a `DeepQNetwork` class with several core components:

```mermaid
classDiagram
    class "DeepQNetwork" {
        +int n_actions
        +int n_features
        +float learning_rate
        +float reward_decay
        +float epsilon
        +int memory_size
        +int batch_size
        +numpy.array memory
        +_build_net()
        +store_transition()
        +choose_action()
        +learn()
    }
    
    class "Evaluation Network" {
        +input: state
        +output: Q-values
        +trainable parameters
    }
    
    class "Target Network" {
        +input: next_state
        +output: target Q-values
        +periodically updated
    }
    
    class "Experience Memory" {
        +store transitions
        +sample batch
    }
    
    "DeepQNetwork" --> "Evaluation Network"
    "DeepQNetwork" --> "Target Network"
    "DeepQNetwork" --> "Experience Memory"
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:19-65]()

## Key Components

### Neural Network Architecture

The implementation uses two identical neural networks:

1. **Evaluation Network**: Used for action selection and is continuously updated
2. **Target Network**: Used for calculating target Q-values, updated periodically to stabilize training

Each network consists of:
- An input layer with size equal to the number of state features
- A hidden layer with 10 neurons and ReLU activation
- An output layer with size equal to the number of possible actions

```mermaid
flowchart LR
    subgraph "Neural Network Architecture"
        Input["Input Layer\n(state features)"] --> Hidden["Hidden Layer\n(10 neurons, ReLU)"]
        Hidden --> Output["Output Layer\n(Q-values for each action)"]
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:66-109]()

### Experience Replay

Experience replay is a crucial component of DQN that helps break correlations between consecutive samples and improves learning stability.

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        StoreExp["store_transition(s,a,r,s')"] --> Memory[("Memory Buffer\n(size=memory_size)")]
        Memory --> Sample["Sample random batch"]
        Sample --> Learning["Update networks"]
    end
```

- The memory buffer stores transitions as `(s, a, r, s')` tuples
- During learning, random batches are sampled from this buffer
- The memory is implemented as a fixed-size numpy array that overwrites old experiences when full

Sources: [contents/6_OpenAI_gym/RL_brain.py:111-121](), [contents/6_OpenAI_gym/RL_brain.py:141-146]()

### Action Selection (ε-greedy Policy)

The algorithm uses an ε-greedy policy for action selection:

- With probability ε: choose the action with the highest predicted Q-value
- With probability 1-ε: choose a random action
- The value of ε gradually increases from an initial value to `epsilon_max`

Sources: [contents/6_OpenAI_gym/RL_brain.py:123-133](), [contents/6_OpenAI_gym/RL_brain.py:196-198]()

### Learning Process

The learning process occurs after collecting enough experiences:

1. Every `replace_target_iter` steps, copy the evaluation network weights to the target network
2. Sample a batch of transitions from the memory
3. Calculate the target Q-values using the Bellman equation:
   ```
   Q(s,a) = r + γ * max Q(s',a')
   ```
4. Update the evaluation network to minimize the squared error between predicted and target Q-values

```mermaid
flowchart TB
    subgraph "DQN Learning Process"
        Start("Learn step") --> CheckReplace{"learn_step_counter %\nreplace_target_iter == 0?"}
        CheckReplace --> |"Yes"| UpdateTarget["Update target network\nwith eval network params"]
        CheckReplace --> |"No"| SampleBatch["Sample batch from memory"]
        UpdateTarget --> SampleBatch
        SampleBatch --> Forward["Forward pass through\neval and target networks"]
        Forward --> CalculateTarget["Calculate target Q-values:\nQ(s,a) = r + γ * max Q(s',a')"]
        CalculateTarget --> UpdateEval["Update eval network\nthrough backpropagation"]
        UpdateEval --> IncreaseEpsilon["Increase epsilon if needed"]
        IncreaseEpsilon --> End("End learn step")
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:135-198]()

## Implementation Details

### Network Initialization

The neural networks are built using TensorFlow with separate collections for the evaluation and target networks:

- `eval_net_params`: Parameters for the evaluation network
- `target_net_params`: Parameters for the target network

This separation allows for easily copying parameters from one network to the other during training.

Sources: [contents/6_OpenAI_gym/RL_brain.py:66-109]()

### Experience Storage

Transitions are stored in a fixed-size memory buffer implemented as a numpy array. When the buffer is full, new experiences overwrite the oldest ones.

```python
# Memory structure:
# [s0, s1, ..., sn, a, r, s0', s1', ..., sn']
# Where s is the state with n features, a is the action,
# r is the reward, and s' is the next state
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:111-121]()

### Q-Value Calculation

The implementation uses the standard Q-learning update rule with a discount factor (gamma):

| Component | Description |
|-----------|-------------|
| Current state (s) | Input to the evaluation network |
| Action (a) | The action taken from state s |
| Reward (r) | Immediate reward received |
| Next state (s') | Input to the target network |
| Q(s,a) | Q-value for taking action a in state s (from evaluation network) |
| max Q(s',a') | Maximum Q-value for next state (from target network) |
| Target Q-value | r + γ * max Q(s',a') |

Sources: [contents/6_OpenAI_gym/RL_brain.py:147-163]()

### Loss Function and Optimization

The algorithm uses mean squared error loss between predicted and target Q-values:

```
loss = mean((Q_target - Q_eval)²)
```

This loss is then minimized using the RMSProp optimizer.

Sources: [contents/6_OpenAI_gym/RL_brain.py:88-91](), [contents/6_OpenAI_gym/RL_brain.py:190-194]()

## Example Environment: Maze

The repository includes a maze environment for testing the DQN algorithm. The environment consists of:

- A red rectangle representing the agent
- Black rectangles representing "hell" (negative reward)
- A yellow circle representing "paradise" (positive reward)
- Empty spaces representing the ground (neutral)

The agent can move in four directions (up, down, left, right) and receives rewards based on its position.

```mermaid
flowchart LR
    subgraph "DQN-Environment Interaction"
        Agent["DeepQNetwork Agent"] -->|"choose_action(s)"| Action["Action (0-3)"]
        Action -->|"step(action)"| Environment["Maze Environment"]
        Environment -->|"Returns (s', r, done)"| Transition["(s, a, r, s')"]
        Transition -->|"store_transition()"| Agent
        Agent -->|"learn()"| Agent
    end
```

Sources: [contents/5_Deep_Q_Network/maze_env.py:27-129]()

## Practical Usage

To use the DQN implementation:

1. Initialize the environment and get its state and action dimensions
2. Create a `DeepQNetwork` instance with the appropriate parameters
3. For each episode:
   - Reset the environment
   - For each step until the episode ends:
     - Choose an action using the DQN
     - Execute the action in the environment
     - Store the transition
     - Periodically call the `learn()` method
     - Update the current state

The algorithm records the cost history during training, which can be visualized using the `plot_cost()` method.

Sources: [contents/6_OpenAI_gym/RL_brain.py:199-205]()

---

# Page: Double DQN

# Double DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5.1_Double_DQN/RL_brain.py](contents/5.1_Double_DQN/RL_brain.py)

</details>



Double DQN is an improved variant of the basic Deep Q-Network algorithm that addresses the overestimation bias problem in standard Q-learning. This page describes the implementation of Double DQN in this repository, its key components, and how it differs from the basic DQN algorithm. For information about the basic DQN implementation, see [Basic DQN](#2.2.1).

## Purpose and Overview

Double DQN was introduced in the paper ["Deep Reinforcement Learning with Double Q-learning"](https://arxiv.org/abs/1509.06461) by van Hasselt et al. It addresses a fundamental issue in Q-learning where the max operation in the standard Q-learning update can lead to overestimation of Q-values. This implementation provides:

- A complete Double DQN implementation using TensorFlow
- The ability to switch between standard DQN and Double DQN for comparison
- A neural network architecture for Q-value approximation
- Experience replay mechanism for improved learning stability

## Double DQN vs Standard DQN

The key difference between Double DQN and standard DQN lies in how the target Q-values are calculated during the learning process:

```mermaid
graph TD
    subgraph "Standard DQN"
        A1["Current State"] --> B1["Evaluation Network"]
        C1["Next State"] --> D1["Target Network"]
        D1 --> E1["Max Q-Value Selection"]
        E1 --> F1["Q-Target Calculation"]
    end
    
    subgraph "Double DQN"
        A2["Current State"] --> B2["Evaluation Network"]
        C2["Next State"] --> D2["Target Network"]
        C2 --> B2'["Evaluation Network"]
        B2' --> E2["Action Selection\n(argmax)"]
        E2 --> D2
        D2 --> F2["Q-Value for Selected Action"]
        F2 --> G2["Q-Target Calculation"]
    end
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:144-150]()

## Implementation Architecture

The Double DQN implementation follows this architecture:

```mermaid
classDiagram
    class DoubleDQN {
        -n_actions
        -n_features
        -learning_rate
        -gamma
        -epsilon
        -replace_target_iter
        -memory_size
        -batch_size
        -double_q
        -memory
        -learn_step_counter
        +__init__()
        +_build_net()
        +store_transition()
        +choose_action()
        +learn()
    }
    
    DoubleDQN --> "Evaluation Network" : updates
    DoubleDQN --> "Target Network" : periodically copies from eval net
    DoubleDQN --> "Experience Memory" : stores transitions
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-33]()

## Network Architecture

The Double DQN implementation uses two identical neural networks:

```mermaid
graph TD
    subgraph "Network Architecture"
        A["Input Layer\n(n_features)"] --> B["Hidden Layer\n(20 units, ReLU)"]
        B --> C["Output Layer\n(n_actions)"]
    end
    
    subgraph "Twin Networks"
        D["Evaluation Network\n(q_eval)"] --- E["Target Network\n(q_next)"]
        F["Parameter Copy\n(every replace_target_iter steps)"] --> E
    end
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:63-96]()

## Core Components

### Initialization and Parameters

The `DoubleDQN` class is initialized with several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| n_actions | required | Number of possible actions |
| n_features | required | Number of state features |
| learning_rate | 0.005 | Learning rate for the optimizer |
| reward_decay | 0.9 | Discount factor (gamma) |
| e_greedy | 0.9 | Maximum exploration probability |
| replace_target_iter | 200 | Steps between target network updates |
| memory_size | 3000 | Size of experience replay buffer |
| batch_size | 32 | Minibatch size for training |
| e_greedy_increment | None | Increment for epsilon after each learning step |
| double_q | True | Flag to use Double DQN (True) or standard DQN (False) |

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-45]()

### Network Construction

The `_build_net()` method creates two identical neural networks:

1. **Evaluation Network** (`q_eval`): Used for action selection and updated through training
2. **Target Network** (`q_next`): Used for calculating target Q-values, updated periodically

Both networks consist of two fully connected layers:
- Input layer: Size of state features
- Hidden layer: 20 neurons with ReLU activation
- Output layer: Size of action space (Q-values for each action)

Sources: [contents/5.1_Double_DQN/RL_brain.py:63-96]()

### Experience Storage and Replay

The implementation uses experience replay to store transitions and sample them for training:

```mermaid
graph LR
    A["Agent Interaction"] --> B["store_transition(s, a, r, s_)"]
    B --> C["Memory Buffer\n(size: memory_size)"]
    D["learn()"] --> E["Sample Batch\n(size: batch_size)"]
    C --> E
    E --> F["Network Update"]
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:98-104](), [contents/5.1_Double_DQN/RL_brain.py:126-130]()

### Action Selection

Action selection uses an epsilon-greedy approach:

```mermaid
graph TD
    A["Observation"] --> B["Forward Pass\nthrough q_eval"]
    B --> C{"Random < epsilon?"}
    C -->|"Yes"| D["Select action with\nmax Q-value"]
    C -->|"No"| E["Select random action"]
    D --> F["Return action"]
    E --> F
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:106-119]()

## Learning Process

The learning process is the core of the Double DQN implementation and occurs in the `learn()` method:

1. **Periodically update target network** (every `replace_target_iter` steps)
2. **Sample batch** from experience replay memory
3. **Calculate Q-values**:
   - Get Q-values for next states from both networks
   - For Double DQN: 
     - Select actions using evaluation network
     - Get Q-values for those actions from target network
   - For standard DQN:
     - Simply take max Q-value from target network
4. **Calculate target Q-values** using the Bellman equation
5. **Update evaluation network** using mean squared error loss

```mermaid
graph TD
    A["Start learn()"] --> B{"learn_step_counter %\nreplace_target_iter == 0?"}
    B -->|"Yes"| C["Update Target Network"]
    B -->|"No"| D["Sample Batch from Memory"]
    C --> D
    D --> E["Get q_next and q_eval4next"]
    E --> F{"double_q == True?"}
    F -->|"Yes"| G["max_act4next = argmax(q_eval4next)\nselected_q_next = q_next[batch_index, max_act4next]"]
    F -->|"No"| H["selected_q_next = max(q_next)"]
    G --> I["Calculate q_target"]
    H --> I
    I --> J["Update q_eval Network"]
    J --> K["Update epsilon"]
    K --> L["Increment learn_step_counter"]
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:121-158]()

The key Double DQN implementation is in the Q-value selection:

```python
if self.double_q:
    # Double DQN: Select action using evaluation net, get value from target net
    max_act4next = np.argmax(q_eval4next, axis=1)
    selected_q_next = q_next[batch_index, max_act4next]
else:
    # Natural DQN: Simply take maximum Q-value from target network
    selected_q_next = np.max(q_next, axis=1)
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:144-148]()

## Usage Example

To use the Double DQN implementation:

1. **Initialize** the agent with appropriate parameters
2. **Interact** with the environment in a loop:
   - Choose actions using `choose_action()`
   - Execute actions in the environment
   - Store transitions using `store_transition()`
   - Periodically call `learn()`

The implementation allows easy switching between Double DQN and standard DQN by setting the `double_q` parameter to `True` or `False`, respectively.

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-33]()

## Advantages of Double DQN

Double DQN offers several advantages over standard DQN:

1. **Reduced Overestimation Bias**: By decoupling action selection and evaluation, Double DQN reduces the overestimation of Q-values
2. **More Stable Learning**: The more accurate Q-value estimates lead to more stable and reliable learning
3. **Improved Performance**: Often achieves better final performance in many environments

Double DQN serves as a foundation for more advanced DQN variants such as [Dueling DQN](#2.2.3) and [Prioritized Experience Replay DQN](#2.2.4), which build upon its improvements to address other aspects of DQN learning.

---

# Page: Dueling DQN

# Dueling DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5.3_Dueling_DQN/RL_brain.py](contents/5.3_Dueling_DQN/RL_brain.py)

</details>



## Purpose and Scope

This page documents the Dueling DQN algorithm implementation in the codebase, which is an advanced variant of the Deep Q-Network (DQN) family. This implementation separates the estimation of state value and action advantages to improve learning efficiency and stability. For information about the basic DQN implementation, see [Basic DQN](#2.2.1), and for Double DQN, see [Double DQN](#2.2.2).

## Introduction to Dueling DQN

Dueling DQN, introduced in the 2016 paper ["Dueling Network Architectures for Deep Reinforcement Learning"](https://arxiv.org/abs/1511.06581), enhances the standard DQN architecture by using two separate estimators:

1. A state value function estimator V(s)
2. An advantage function estimator A(s,a)

This architectural change allows the network to learn which states are valuable without having to learn the effect of each action for each state, leading to more efficient learning, particularly in states where actions don't affect the environment significantly.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:1-9]()

## Network Architecture

### Dueling Network Structure

```mermaid
graph TD
    subgraph "Dueling DQN Architecture"
        Input["Input State"] --> FC1["Fully Connected Layer (n_features → 20)"]
        FC1 --> ValueStream["Value Stream"]
        FC1 --> AdvStream["Advantage Stream"]
        ValueStream --> V["V(s): State Value (20 → 1)"]
        AdvStream --> A["A(s,a): Action Advantage (20 → n_actions)"]
        V --> Q["Q Value Aggregation"]
        A --> Q
        Q --> Output["Q(s,a) = V(s) + (A(s,a) - mean(A(s,:)))"]
    end
```

The distinguishing feature of Dueling DQN is the parallel value and advantage streams after the shared feature extraction layer. The Q-values are computed by combining the state value with the action advantages.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:63-90]()

### Dueling DQN vs. Standard DQN

```mermaid
graph LR
    subgraph "Standard DQN"
        I1["Input"] --> F1["Features"] 
        F1 --> Q1["Q-Values"]
    end
    
    subgraph "Dueling DQN"
        I2["Input"] --> F2["Features"]
        F2 --> V["Value Function"]
        F2 --> A["Advantage Function"]
        V --> Q2["Q-Values"]
        A --> Q2
    end
```

While standard DQN directly estimates Q-values for each action, Dueling DQN explicitly decomposes Q-values into state values and action advantages, enabling more efficient learning.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:70-88]()

## Implementation Details

### Class Structure

The Dueling DQN algorithm is implemented in the `DuelingDQN` class which inherits the core design patterns from other DQN variants.

```mermaid
classDiagram
    class DuelingDQN {
        +int n_actions
        +int n_features
        +float learning_rate
        +float reward_decay
        +float epsilon_max
        +int replace_target_iter
        +int memory_size
        +int batch_size
        +bool dueling
        +__init__()
        +_build_net()
        +store_transition()
        +choose_action()
        +learn()
    }
```

The class includes a `dueling` flag to toggle between standard DQN and Dueling DQN architectures, making it easy to compare performance.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:18-33](), [contents/5.3_Dueling_DQN/RL_brain.py:45]()

### Network Construction

The neural network architecture is built in the `_build_net` method:

1. A shared feature extraction layer
2. When `dueling=True`:
   - A Value stream that outputs V(s)
   - An Advantage stream that outputs A(s,a)
   - A special aggregation layer that combines them into Q-values
3. When `dueling=False`:
   - A standard DQN architecture that directly outputs Q-values

The key formula for combining the value and advantage functions is:

Q(s,a) = V(s) + (A(s,a) - mean(A(s,:)))

This subtraction of the mean advantage serves to improve identifiability without changing the relative rank of Q-values.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:63-90](), [contents/5.3_Dueling_DQN/RL_brain.py:83]()

### Training Process Flow

```mermaid
flowchart TD
    Start["Agent Initialization"] --> Loop["Main Loop"]
    Loop --> Choose["Choose Action"]
    Choose --> Interact["Interact with Environment"]
    Interact --> Store["Store Transition"]
    Store --> Learn["Learn (if enough samples)"]
    Learn --> ReplaceQ["Replace Target Network (if needed)"]
    ReplaceQ --> Loop
    
    subgraph "Learning Process"
        Learn --> Sample["Sample Batch from Memory"]
        Sample --> Pred["Predict Q-Values"]
        Pred --> Target["Calculate Q-Targets"]
        Target --> Update["Update Network"]
    end
```

The training loop follows a typical DQN workflow, with the Dueling architecture affecting only the network structure, not the overall algorithm flow.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:131-156]()

## Key Components

### Experience Replay

The implementation uses experience replay to store and randomly sample transitions (state, action, reward, next state), breaking correlations between consecutive samples:

```
self.memory = np.zeros((self.memory_size, n_features*2+2))
```

Each row in the memory buffer contains:
- Current state (`n_features` values)
- Action (1 value)
- Reward (1 value)
- Next state (`n_features` values)

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:48](), [contents/5.3_Dueling_DQN/RL_brain.py:114-120]()

### Target Network Updates

Like standard DQN, Dueling DQN uses a separate target network to stabilize training:

```python
if self.learn_step_counter % self.replace_target_iter == 0:
    self.sess.run(self.replace_target_op)
```

The target network parameters are periodically updated to match the evaluation network.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:132-134]()

### Q-Value Calculation

The Q-value calculation is the most distinctive feature of Dueling DQN:

```python
out = self.V + (self.A - tf.reduce_mean(self.A, axis=1, keep_dims=True))
```

This formulation ensures:
1. The advantage function has zero mean across actions
2. The state value function provides a baseline
3. The resulting Q-values maintain their relative ordering

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:83]()

## Implementation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_actions` | - | Number of possible actions in the environment |
| `n_features` | - | Dimension of state features |
| `learning_rate` | 0.001 | Learning rate for optimizer |
| `reward_decay` | 0.9 | Discount factor for future rewards (gamma) |
| `e_greedy` | 0.9 | Epsilon value for epsilon-greedy policy |
| `replace_target_iter` | 200 | Steps between target network updates |
| `memory_size` | 500 | Size of replay memory buffer |
| `batch_size` | 32 | Size of training batches |
| `e_greedy_increment` | None | Incremental value for epsilon annealing |
| `output_graph` | False | Whether to output TensorFlow graph |
| `dueling` | True | Whether to use dueling architecture |

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:19-32]()

## Usage Example

To use Dueling DQN for a reinforcement learning task:

1. Initialize the DuelingDQN agent with environment parameters:
   ```python
   dueling_dqn = DuelingDQN(
       n_actions=n_actions,
       n_features=n_features,
       dueling=True  # Set to False for standard DQN
   )
   ```

2. In the environment interaction loop:
   ```python
   # Choose action based on current state
   action = dueling_dqn.choose_action(state)
   
   # Perform action and get new state, reward
   next_state, reward, done, _ = env.step(action)
   
   # Store the transition
   dueling_dqn.store_transition(state, action, reward, next_state)
   
   # Learn when enough samples are available
   if dueling_dqn.memory_counter > dueling_dqn.memory_size:
       dueling_dqn.learn()
   ```

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:114-156]()

## Advantages of Dueling DQN

1. **Improved Learning Efficiency**: By decoupling state value from action advantages, the network can learn state values without having to learn the effect of each action.

2. **Better Policy Evaluation**: In many states, the choice of action may not affect the outcome significantly. The dueling architecture can learn this inherently.

3. **Generalization Across Actions**: Sharing the state value function across all actions allows for better generalization.

4. **Reduced Overestimation**: When combined with Double DQN techniques, Dueling DQN can further reduce value overestimation.

Sources: [contents/5.3_Dueling_DQN/RL_brain.py:70-83]()

---

# Page: Prioritized Experience Replay DQN

# Prioritized Experience Replay DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5.2_Prioritized_Replay_DQN/RL_brain.py](contents/5.2_Prioritized_Replay_DQN/RL_brain.py)

</details>



## Purpose and Scope

This document details the Prioritized Experience Replay (PER) extension to Deep Q-Networks (DQN). PER enhances learning efficiency by sampling more important transitions more frequently, rather than uniformly sampling from the replay buffer. For information about the basic DQN implementation, see [Basic DQN](#2.2.1). For other DQN variants, see [Double DQN](#2.2.2) and [Dueling DQN](#2.2.3).

## Key Concepts

Prioritized Experience Replay addresses a key limitation in standard DQN: uniform sampling from the replay buffer treats all experiences equally, regardless of their informational value. PER instead prioritizes transitions with higher Temporal-Difference (TD) errors, which indicate experiences from which the agent can learn more effectively.

### Core Components

1. **Priority Assignment**: Transitions with higher TD errors receive higher sampling priority
2. **Importance Sampling**: Corrects the bias introduced by non-uniform sampling
3. **SumTree Data Structure**: Efficiently stores and samples transitions based on priority

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:2-4]()

## SumTree Data Structure

The SumTree is a specialized binary tree that efficiently stores priorities and enables proportional sampling based on those priorities.

### SumTree Diagram

```mermaid
graph TD
    subgraph "SumTree Structure"
        Root["Root Node: Total Priority Sum"] --> L1["Left Child"]
        Root --> R1["Right Child"]
        L1 --> L2["Left Grandchild"]
        L1 --> R2["Right Grandchild"]
        R1 --> L3["Left Grandchild"]
        R1 --> R3["Right Grandchild"]
        
        L2 --> P1["Priority Value 1"]
        R2 --> P2["Priority Value 2"]
        L3 --> P3["Priority Value 3"]
        R3 --> P4["Priority Value 4"]
    end
    
    subgraph "Data Storage"
        P1 -.- D1["Transition 1 (s,a,r,s')"]
        P2 -.- D2["Transition 2 (s,a,r,s')"]
        P3 -.- D3["Transition 3 (s,a,r,s')"]
        P4 -.- D4["Transition 4 (s,a,r,s')"]
    end
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:18-86]()

### Key SumTree Operations

1. **Add**: Adds a new transition with given priority
2. **Update**: Updates priority value and propagates changes up the tree
3. **Get Leaf**: Samples a transition based on a priority value between 0 and total priority

The implementation uses an array representation of the tree where:
- Parent nodes (index 0 to capacity-2) store sum of child priorities
- Leaf nodes (index capacity-1 to 2*capacity-2) store individual transition priorities
- Data array stores the actual transition tuples

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:36-82]()

## Memory Management with PER

The Memory class builds upon SumTree to implement the complete prioritized experience replay mechanism.

### Memory Architecture

```mermaid
graph TD
    subgraph "Memory Class"
        Store["store(transition)"] --> ST["SumTree.add()"]
        Sample["sample(batch_size)"] --> SG["SumTree.get_leaf()"]
        BatchUpdate["batch_update(indices, errors)"] --> SU["SumTree.update()"]
    end
    
    subgraph "Parameters"
        Alpha["alpha: Priority Exponent (0.6)"]
        Beta["beta: IS Weight Exponent (0.4→1.0)"]
        Epsilon["epsilon: Small Constant (0.01)"]
    end
    
    Sample --> ISW["Calculate Importance Sampling Weights"]
    BatchUpdate --> CP["Clip and Power Errors"]
    
    Alpha --> CP
    Beta --> ISW
    Epsilon --> CP
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:89-129]()

### Key Memory Parameters

- **epsilon (0.01)**: Small constant added to TD errors to ensure non-zero priority
- **alpha (0.6)**: Determines how much prioritization is used (0 = uniform, 1 = full prioritization)
- **beta (0.4 → 1.0)**: Controls importance sampling weight; starts low and increases to 1

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:94-98]()

## PER-DQN Implementation

The DQNPrioritizedReplay class integrates prioritized experience replay with the standard DQN algorithm.

### Architecture Diagram

```mermaid
graph TB
    subgraph "DQNPrioritizedReplay Class"
        Init["__init__()"] --> BuildNet["_build_net()"]
        Choose["choose_action()"] --> QEval["q_eval Network"]
        Store["store_transition()"] --> MemStore["Memory.store()"]
        Learn["learn()"] --> Sample["Memory.sample()"]
        Learn --> CalcTarget["Calculate Q-target"]
        Learn --> UpdateNet["Update Eval Network"]
        Learn --> UpdatePriorities["Memory.batch_update()"]
    end
    
    subgraph "Neural Networks"
        QEval --> Output["Action Values"]
        QNext["q_next Network"] --> NextValues["Next State Values"]
    end
    
    subgraph "Experience Management"
        Memory["Memory (SumTree)"] --> Transitions["Prioritized Transitions"]
        Transitions --> Sample
        UpdatePriorities --> Memory
    end
    
    Environment["Environment"] --> State["State"]
    State --> Choose
    Choose --> Action["Action"]
    Action --> Environment
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    
    State --> Store
    Action --> Store
    Reward --> Store
    NextState --> Store
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:132-145](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:184-223]()

### Algorithm Flow

1. **Initialization**:
   - Create evaluation and target networks
   - Initialize Memory with SumTree if prioritized=True
   - Set hyperparameters (alpha, beta, epsilon)

2. **Store Transition**:
   - New experiences are stored with maximum priority to ensure they're sampled at least once
   - For non-prioritized mode, transitions are stored in a circular buffer

3. **Action Selection**:
   - Epsilon-greedy policy based on Q-values from evaluation network

4. **Learning Process**:
   - Sample batch based on priorities (or randomly if non-prioritized)
   - Calculate importance sampling weights to correct bias
   - Compute TD targets and errors
   - Update network weights
   - Update transition priorities based on new TD errors

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:224-282]()

## Implementation Details

### Network Structure

The implementation uses two identical neural networks:
- **Evaluation Network**: Computes Q-values for current states
- **Target Network**: Provides stable Q-value targets for learning

Each network consists of:
- Input layer (state features)
- Hidden layer with 20 units and ReLU activation
- Output layer (Q-values for each action)

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:184-222]()

### Priority Update Mechanism

1. Calculate absolute TD errors: `|Q_target - Q_eval|`
2. Convert errors to priorities: `(error + epsilon)^alpha`
3. Update SumTree with new priorities
4. Propagate changes upward through the tree

This ensures that transitions with higher errors have higher sampling probability in future batches.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:268-273]()

### Importance Sampling

To correct the bias introduced by non-uniform sampling:
1. Calculate sampling probabilities: `p(i) = priority(i) / sum(priorities)`
2. Compute importance-sampling weights: `w(i) = (N * p(i))^(-beta)`
3. Normalize weights by dividing by max weight
4. Use weights to scale TD errors in loss function

The beta parameter starts at 0.4 and gradually increases to 1.0, reducing bias over time.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:109-121](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:211-212]()

## Key Parameters and Configurations

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| alpha | 0.6 | Controls degree of prioritization (higher = more prioritization) |
| beta | 0.4 → 1.0 | Controls importance sampling correction (increases during training) |
| epsilon | 0.01 | Prevents zero priority for transitions |
| memory_size | 10000 | Capacity of replay buffer |
| batch_size | 32 | Number of transitions sampled per learning step |
| replace_target_iter | 500 | Frequency of target network updates |

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:94-98](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:133-147]()

## Advantages and Limitations

### Advantages
- More efficient learning by focusing on informative transitions
- Better performance with limited memory capacity
- Can learn rare but significant events more effectively

### Limitations
- More complex implementation than standard DQN
- Introduces bias that must be corrected with importance sampling
- Computationally more expensive due to priority calculations and tree operations
- Requires tuning of additional hyperparameters (alpha, beta)

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:2-4]()

## Integration with Other DQN Variants

Prioritized Experience Replay is complementary to other DQN improvements like Double DQN and Dueling DQN. They can be combined to create more advanced DQN variants. This implementation focuses on Prioritized Experience Replay alone, but the codebase provides separate implementations for other variants.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:159-160]()

---

# Page: Policy-Based and Actor-Critic Methods

# Policy-Based and Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This page provides an introduction to policy-based and actor-critic reinforcement learning methods implemented in this repository. Unlike value-based methods like Q-learning and DQN (covered in [Basic Value-Based Methods](#2.1) and [Deep Q-Network Family](#2.2)), policy-based methods directly parameterize and learn the policy without necessarily estimating a value function. Actor-critic methods combine aspects of both approaches by learning both a policy (actor) and a value function (critic).

For detailed explanations of specific implementations, refer to the subpages: [Actor-Critic Methods](#2.3.1), [A3C](#2.3.2), [Advanced A3C Implementations](#2.3.3), [DDPG](#2.3.4), [PPO](#2.3.5), and [Distributed PPO](#2.3.6).

## Understanding Policy-Based Methods

Policy-based methods directly optimize the policy function without necessarily learning a value function. The policy π(a|s) maps states to a probability distribution over actions, telling the agent what action to take in each state.

**Policy-Based Method Workflow**

```mermaid
graph TD
    S["State s"] --> P["Policy Network π(a|s)"]
    P --> A["Action a"]
    A --> E["Environment"]
    E --> R["Reward r"]
    E --> NS["Next State s'"]
    R --> U["Update Policy"]
    NS --> S
    U --> P
```

Sources: README.md

### Key advantages of policy-based methods:

| Advantage | Description |
|-----------|-------------|
| **Continuous action spaces** | Can naturally handle continuous action spaces without discretization |
| **Stochastic policies** | Can learn stochastic policies, important for certain problems |
| **Improved convergence** | Better convergence properties in many cases |
| **High-dimensional actions** | More effective with high-dimensional action spaces |

In this repository, the main policy-based methods implemented are:
- **Policy Gradient (PG)**: A classic policy-based algorithm that uses the REINFORCE technique
- **Proximal Policy Optimization (PPO)**: A more advanced algorithm that constrains policy updates for stability

## Actor-Critic Methods

Actor-critic methods combine policy-based and value-based approaches by maintaining both:
- **Actor**: The policy network that decides which action to take
- **Critic**: The value network that evaluates the actions taken by the actor

**Actor-Critic Method Workflow**

```mermaid
graph TD
    S["State s"] --> A["Actor Network π(a|s)"]
    S --> C["Critic Network V(s)"]
    A --> Action["Action a"]
    Action --> E["Environment"]
    E --> R["Reward r"]
    E --> NS["Next State s'"]
    NS --> C
    R --> TD["TD Error"]
    TD --> UA["Update Actor"]
    TD --> UC["Update Critic"]
    UA --> A
    UC --> C
    NS --> S
```

Sources: README.md

This hybrid approach leverages the advantages of both paradigms:
- Reduced variance in updates compared to pure policy gradient methods
- Ability to handle continuous action spaces unlike most value-based methods
- More stable and efficient learning process

The main actor-critic methods implemented in this repository are:
- **Actor-Critic (AC)**: Basic implementation combining policy and value networks
- **Asynchronous Advantage Actor-Critic (A3C)**: Uses multiple parallel agents to update a global network
- **Deep Deterministic Policy Gradient (DDPG)**: Specialized for continuous action spaces, combining DQN techniques with policy gradient

## Comparison of Approaches

| Aspect | Value-Based Methods | Policy-Based Methods | Actor-Critic Methods |
|--------|---------------------|----------------------|----------------------|
| Learning Target | Value function | Policy directly | Both policy and value |
| Policy Type | Usually deterministic | Can be stochastic | Can be stochastic |
| Action Space | Mainly discrete | Discrete or continuous | Discrete or continuous |
| Stability | Can be unstable | More stable | Most stable |
| Variance | Low variance | High variance | Medium variance |
| Sample Efficiency | Higher | Lower | Medium to high |
| Examples | Q-Learning, DQN | REINFORCE, PPO | AC, A3C, DDPG |

## Algorithm Hierarchy

**Reinforcement Learning Algorithm Hierarchy**

```mermaid
graph TD
    RL["Reinforcement Learning"] --> VB["Value-Based Methods"]
    RL --> PB["Policy-Based Methods"]
    RL --> AC["Actor-Critic Methods"]
    
    VB --> QL["Q-Learning"]
    VB --> DQN["Deep Q-Network Family"]
    
    PB --> PG["Policy Gradient (REINFORCE)"]
    PB --> PPO["Proximal Policy Optimization"]
    
    AC --> BasicAC["Actor-Critic"]
    AC --> A3C["Asynchronous Advantage Actor-Critic"]
    AC --> DDPG["Deep Deterministic Policy Gradient"]
    
    PG -.-> BasicAC
    BasicAC -.-> A3C
    BasicAC -.-> DDPG
```

Sources: README.md

## Repository Implementation Mapping

**Algorithm to Implementation Mapping**

```mermaid
graph TD
    subgraph "Algorithm Concepts"
        PG["Policy Gradient (REINFORCE)"]
        AC["Actor-Critic"]
        A3C["A3C"]
        DDPG["DDPG"]
        PPO["PPO"]
    end
    
    subgraph "Repository Implementation"
        PGImpl["PolicyGradient class in contents/7_Policy_gradient_softmax"]
        ACImpl["Actor and Critic classes in contents/8_Actor_Critic_Advantage"]
        A3CImpl["ACNet and Worker classes in contents/10_A3C"]
        DDPGImpl["DDPG class in contents/9_Deep_Deterministic_Policy_Gradient_DDPG"]
        PPOImpl["PPO class in contents/12_Proximal_Policy_Optimization"]
    end
    
    PG --> PGImpl
    AC --> ACImpl
    A3C --> A3CImpl
    DDPG --> DDPGImpl
    PPO --> PPOImpl
```

Sources: README.md

## Core Components of Actor-Critic Methods

**Actor-Critic Architecture**

```mermaid
graph TD
    subgraph "Actor Component"
        PolicyNetwork["Policy Network"]
        ActionSelection["Action Selection"]
        PolicyUpdate["Policy Update"]
    end
    
    subgraph "Critic Component"
        ValueNetwork["Value Network"]
        ValueEstimation["Value Estimation"]
        AdvantageFn["Advantage Calculation"]
    end
    
    subgraph "Shared Elements"
        State["State Input"]
        Loss["Combined Loss Function"]
        Optimization["Optimization Process"]
    end
    
    State --> PolicyNetwork
    State --> ValueNetwork
    PolicyNetwork --> ActionSelection
    ValueNetwork --> ValueEstimation
    ValueEstimation --> AdvantageFn
    AdvantageFn --> PolicyUpdate
    PolicyUpdate --> Loss
    ValueEstimation --> Loss
    Loss --> Optimization
    Optimization --> PolicyNetwork
    Optimization --> ValueNetwork
```

Sources: README.md

## Repository Structure

The policy-based and actor-critic methods are organized in the following directories:

1. **Policy Gradient**: `contents/7_Policy_gradient_softmax`
   - Classic REINFORCE algorithm implementation
   - Main class: `PolicyGradient` 
   - Uses softmax output layer for action probability distribution

2. **Actor-Critic**: `contents/8_Actor_Critic_Advantage`
   - Basic Actor-Critic implementation with advantage function
   - Main classes: `Actor` and `Critic`
   - Uses TD error for advantage estimation

3. **DDPG**: `contents/9_Deep_Deterministic_Policy_Gradient_DDPG`
   - Implementation for continuous action spaces
   - Main class: `DDPG`
   - Uses separate actor and critic networks with target networks for stability

4. **A3C**: `contents/10_A3C`
   - Parallel implementation with multiple workers
   - Main classes: `ACNet` and `Worker`
   - Supports both discrete and continuous action spaces
   - Uses threading for parallelization

5. **PPO**: `contents/12_Proximal_Policy_Optimization`
   - Stable policy optimization implementation
   - Main class: `PPO`
   - Includes distributed implementation in separate files
   - Uses clipped surrogate objective for stable updates

Each implementation includes environment-specific adaptations and demonstrations of the algorithm's capabilities. The repository follows a consistent pattern of organizing code into agent classes that contain policy and/or value networks, along with methods for action selection, memory storage, and network updates.

For detailed explanations of each algorithm and its implementation, please refer to the specific subpages linked at the top of this page.

Sources: README.md

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py](contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py)

</details>



## Purpose and Scope

This document describes Actor-Critic methods as implemented in the reinforcement learning codebase. Actor-Critic methods combine elements of both value-based and policy-based approaches to reinforcement learning, providing a powerful framework for solving complex control problems. This page focuses on the basic Actor-Critic architecture and implementation for continuous action spaces.

For more advanced Actor-Critic implementations, see [A3C: Asynchronous Advantage Actor-Critic](#2.3.2) and [DDPG: Deep Deterministic Policy Gradient](#2.3.4).

## Introduction to Actor-Critic Methods

Actor-Critic methods are hybrid approaches that combine the advantages of both policy-based and value-based methods. They consist of two main components:

1. **Actor**: Determines the policy (how the agent chooses actions)
2. **Critic**: Evaluates the policy by estimating value functions

This architecture allows for more stable learning compared to pure policy gradient methods, while still being able to handle continuous action spaces and learn stochastic policies.

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:22-83](), [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:84-123]()

## Actor-Critic Architecture

```mermaid
graph TD
    subgraph "Actor-Critic System"
        S["State Input"] --> A["Actor Network"]
        S --> C["Critic Network"]
        A --> Action["Action Output"]
        C --> V["State Value V(s)"]
        
        State["Next State"] --> C
        R["Reward"] --> TD["TD-Error Calculation"]
        V --> TD
        
        TD --> A_update["Actor Update"]
        TD --> C_update["Critic Update"]
    end
    
    Action --> Environment["Environment"]
    Environment --> R
    Environment --> State
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:152-178]()

The Actor-Critic architecture implements two neural networks that work together:

1. **Actor Network**: Outputs a policy (probability distribution over actions)
2. **Critic Network**: Estimates the value function to evaluate the actor's policy

The key insight is using the Temporal Difference (TD) error as an advantage estimate to guide policy improvement. The TD error represents the difference between the expected return and the actual observed return, providing a more accurate learning signal.

## Implementation Details

### Actor Component

The Actor component is responsible for learning the policy that maps states to actions. In the repository implementation, the Actor:

1. Takes a state as input
2. Outputs parameters of a probability distribution over actions
3. Uses the TD error from the Critic as a learning signal
4. Updates its policy to maximize expected return

```mermaid
graph TD
    subgraph "Actor Network Implementation"
        S["State Input"] --> L1["Hidden Layer (30 units, ReLU)"]
        L1 --> mu["mu Layer (tanh activation)"]
        L1 --> sigma["sigma Layer (softplus activation)"]
        mu --> Normal["Normal Distribution"]
        sigma --> Normal
        Normal --> Action["Sample Action"]
        TD["TD-Error from Critic"] --> Loss["Policy Loss Calculation"]
        Action --> Loss
        Loss --> Update["Network Update"]
    end
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:23-81]()

The Actor class implements a neural network that outputs the mean (`mu`) and standard deviation (`sigma`) of a normal distribution. Actions are sampled from this distribution, allowing for both exploration (through randomness) and exploitation (through the learned mean).

Key features of the Actor implementation:
- Uses a normal distribution to model continuous actions
- Includes entropy regularization to encourage exploration
- Uses the TD error from the Critic as the advantage function
- Clips actions to stay within environment bounds

### Critic Component

The Critic component estimates the value function V(s), which represents the expected return from a given state. In the repository implementation, the Critic:

1. Takes a state as input
2. Outputs the estimated state value
3. Uses the observed rewards and next state values to compute the TD error
4. Updates its value estimates to minimize the TD error

```mermaid
graph TD
    subgraph "Critic Network Implementation"
        S["State Input"] --> L1["Hidden Layer (30 units, ReLU)"]
        L1 --> V["Value Output (Linear)"]
        R["Reward"] --> TD["TD-Error Calculation"]
        V --> TD
        Next_V["Next State Value"] --> TD
        TD --> Loss["Squared TD-Error Loss"]
        Loss --> Update["Network Update"]
    end
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:84-123]()

The Critic class implements a neural network that estimates the state value function. It's trained to minimize the squared TD error, which is the difference between the expected return (reward plus discounted next state value) and the current state value estimate.

## Training Process

The Actor-Critic training loop follows these steps:

1. Initialize Actor and Critic networks
2. For each episode:
   - Reset the environment
   - For each timestep:
     - Actor selects an action based on current state
     - Environment returns next state, reward, and done flag
     - Critic computes TD error using reward and next state value
     - Critic updates its value function using TD error
     - Actor updates its policy using the TD error
     - Transition to next state

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Actor
    participant C as Critic
    
    Note over E,C: Episode Start
    E->>A: Initial State s
    loop Each Timestep
        A->>E: Action a ~ π(a|s)
        E->>C: Next State s', Reward r
        C->>C: Compute V(s), V(s')
        C->>C: Calculate TD-Error = r + γV(s') - V(s)
        C->>C: Update Critic (minimize squared TD-Error)
        C->>A: TD-Error
        A->>A: Update Actor (maximize log(π(a|s)) * TD-Error)
        Note over E,A: State s = s'
    end
    Note over E,C: Episode End
```

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:152-178]()

## Example: Continuous Action Space with Pendulum

The repository implements Actor-Critic for the Pendulum environment, which has:
- Continuous state space: 3 dimensions (angle, angular velocity)
- Continuous action space: 1 dimension (torque applied to pendulum)
- Goal: Keep the pendulum upright

This implementation demonstrates several key aspects of Actor-Critic for continuous action spaces:

1. **Normal distribution for action selection**: The Actor outputs the mean and standard deviation of a normal distribution, from which actions are sampled.
2. **Bounded action space**: Actions are clipped to stay within the environment's action bounds.
3. **Reward scaling**: Rewards are scaled to stabilize learning.

Key hyperparameters used:
- Discount factor (GAMMA): 0.9
- Actor learning rate: 0.001
- Critic learning rate: 0.01
- Episode steps: 200
- Hidden layer units: 30

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:126-150]()

## Advantages and Limitations

### Advantages of Actor-Critic Methods

1. **Reduced variance**: Compared to pure policy gradient methods, using a critic reduces the variance of the policy gradient, leading to more stable learning.
2. **Continuous action spaces**: Can naturally handle continuous action spaces, unlike basic value-based methods like Q-learning.
3. **Online updates**: Can update the policy with each step, rather than waiting until the end of an episode.
4. **Stochastic policies**: Can learn stochastic policies, which can be beneficial for exploration.

### Limitations

1. **Instability**: As noted in the code comment, this basic implementation may oscillate and struggle to converge consistently.
2. **Hyperparameter sensitivity**: Performance can be sensitive to learning rates and network architectures.
3. **Two networks**: Requires training two separate networks, increasing computational complexity.

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:1-13]()

## Implementation Notes

The implementation in this repository:
- Uses TensorFlow 1.x for neural network implementation
- Uses separate learning rates for Actor (0.001) and Critic (0.01)
- Includes entropy regularization to encourage exploration
- Uses Adam optimizer for both networks
- Has a simple network architecture with one hidden layer of 30 units
- Normalizes rewards for stability

Sources: [contents/8_Actor_Critic_Advantage/AC_continue_Pendulum.py:14-178]()

## Related Advanced Methods

The basic Actor-Critic implementation serves as a foundation for more advanced methods in the repository:

1. **A3C (Asynchronous Advantage Actor-Critic)** - Extends Actor-Critic with parallel agents and uses advantage function more explicitly.
   - See: [A3C: Asynchronous Advantage Actor-Critic](#2.3.2)

2. **DDPG (Deep Deterministic Policy Gradient)** - Actor-Critic variant for deterministic policies with experience replay and target networks.
   - See: [DDPG: Deep Deterministic Policy Gradient](#2.3.4)

These advanced methods address some of the limitations of the basic Actor-Critic approach, offering improved stability and performance.

---

# Page: A3C: Asynchronous Advantage Actor-Critic

# A3C: Asynchronous Advantage Actor-Critic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/10_A3C/A3C_continuous_action.py](contents/10_A3C/A3C_continuous_action.py)
- [contents/10_A3C/A3C_discrete_action.py](contents/10_A3C/A3C_discrete_action.py)

</details>



## Purpose and Scope

This document describes the A3C (Asynchronous Advantage Actor-Critic) algorithm implementation in the TensorFlow reinforcement learning repository. A3C is an advanced actor-critic method that uses multiple parallel agents to efficiently gather experience and update a global network. This page covers both discrete and continuous action space implementations of A3C, focusing on architectural components and data flow. For basic Actor-Critic methods, see [Actor-Critic Methods](#2.3.1), and for more advanced A3C variants, see [Advanced A3C Implementations](#2.3.3).

## Algorithm Overview

A3C introduces two key innovations to the actor-critic framework:

1. **Asynchronous**: Multiple worker agents interact with their own copies of the environment in parallel, updating a shared global network periodically
2. **Advantage**: Uses advantage function (A = Q - V) instead of just the value function to reduce variance in policy gradients

```mermaid
flowchart TB
    subgraph "Global Network"
        GN["GLOBAL_NET_SCOPE"]
        GA["Global Actor"]
        GC["Global Critic"]
    end

    subgraph "Worker 1"
        W1["Worker_1"]
        LA1["Local Actor"]
        LC1["Local Critic"]
        E1["Environment 1"]
    end

    subgraph "Worker 2"
        W2["Worker_2"]
        LA2["Local Actor"]
        LC2["Local Critic"]
        E2["Environment 2"]
    end

    subgraph "Worker N"
        WN["Worker_N"]
        LAN["Local Actor"]
        LCN["Local Critic"]
        EN["Environment N"]
    end

    GN --> GA & GC
    
    LA1 --> E1
    E1 --> LC1
    LA1 & LC1 --> W1
    W1 -- "Push gradients" --> GA & GC
    GA & GC -- "Pull parameters" --> LA1 & LC1
    
    LA2 --> E2
    E2 --> LC2
    LA2 & LC2 --> W2
    W2 -- "Push gradients" --> GA & GC
    GA & GC -- "Pull parameters" --> LA2 & LC2
    
    LAN --> EN
    EN --> LCN
    LAN & LCN --> WN
    WN -- "Push gradients" --> GA & GC
    GA & GC -- "Pull parameters" --> LAN & LCN
```

**A3C Architecture Diagram showing parallel workers and global network**

Sources: [contents/10_A3C/A3C_discrete_action.py:42-103](), [contents/10_A3C/A3C_continuous_action.py:44-110]()

## Core Components

### ACNet Class

The `ACNet` class forms the neural network architecture for both global and local networks. It contains:

1. **Actor Network**: Estimates policy π(a|s)
   - For discrete actions: Outputs action probabilities via softmax
   - For continuous actions: Outputs mean (μ) and standard deviation (σ) via tanh and softplus

2. **Critic Network**: Estimates state value V(s)
   - Single output representing the value of current state

3. **Network Operations**:
   - `pull_global`: Copy parameters from global to local network
   - `update_global`: Apply gradients from local to global network
   - `choose_action`: Select actions based on current policy

```mermaid
classDiagram
    class ACNet {
        +s: tf.placeholder
        +a_his: tf.placeholder
        +v_target: tf.placeholder
        +a_params: list
        +c_params: list
        +a_loss: tensor
        +c_loss: tensor
        +_build_net(scope)
        +update_global(feed_dict)
        +pull_global()
        +choose_action(s)
    }

    class DiscreteACNet {
        +a_prob: softmax output
        +v: value output
    }

    class ContinuousACNet {
        +mu: tanh output
        +sigma: softplus output
        +v: value output
        +A: sampled action
    }

    ACNet <|-- DiscreteACNet
    ACNet <|-- ContinuousACNet
```

**ACNet class structure diagram**

Sources: [contents/10_A3C/A3C_discrete_action.py:42-103](), [contents/10_A3C/A3C_continuous_action.py:44-110]()

### Worker Class

The `Worker` class manages individual agents that interact with environment copies, with the following responsibilities:

1. Initialize local environment and network
2. Collect transitions (state, action, reward) in local buffers
3. Calculate n-step returns for advantage estimation
4. Update global network periodically
5. Synchronize local network with global network

Sources: [contents/10_A3C/A3C_discrete_action.py:106-165](), [contents/10_A3C/A3C_continuous_action.py:113-172]()

## Implementation Variants

### Discrete Action Implementation

The discrete action implementation is designed for environments with a fixed number of distinct actions (e.g., CartPole):

- **Policy Output**: Softmax distribution over discrete actions
- **Action Selection**: Categorical sampling from action probabilities
- **Loss Function**: Combines policy gradient loss and value function loss
- **Entropy Bonus**: Encourages exploration by adding policy entropy

Key code elements:
- Policy network outputs probabilities: [contents/10_A3C/A3C_discrete_action.py:85]()
- Action selection via sampling: [contents/10_A3C/A3C_discrete_action.py:100-102]()
- Loss calculation: [contents/10_A3C/A3C_discrete_action.py:58-67]()

### Continuous Action Implementation

The continuous action implementation handles environments with continuous action spaces (e.g., Pendulum):

- **Policy Output**: Gaussian distribution parameters (μ, σ)
- **Action Selection**: Sampling from normal distribution and clipping
- **Loss Function**: Based on log probability of selected actions
- **Action Bounds**: Enforces action limits from environment

Key code elements:
- Policy network outputs mean and standard deviation: [contents/10_A3C/A3C_continuous_action.py:93-94]()
- Gaussian distribution creation: [contents/10_A3C/A3C_continuous_action.py:66]()
- Action selection and clipping: [contents/10_A3C/A3C_continuous_action.py:76]()

## Data Flow and Update Process

```mermaid
sequenceDiagram
    participant W as Worker
    participant LA as Local Actor
    participant LC as Local Critic
    participant E as Environment
    participant GA as Global Actor
    participant GC as Global Critic

    Note over W,GC: Update every UPDATE_GLOBAL_ITER steps or when episode ends
    
    loop Until MAX_GLOBAL_EP episodes
        W->>LA: Request action
        LA->>W: Return a ~ π(a|s)
        W->>E: Execute action a
        E->>W: Return s', r, done
        W->>W: Store (s, a, r) in buffer
        
        alt Buffer full or episode ends
            W->>LC: Get V(s')
            W->>W: Calculate n-step returns
            W->>GA: Update global actor (push gradients)
            W->>GC: Update global critic (push gradients)
            W->>LA: Synchronize (pull parameters)
            W->>LC: Synchronize (pull parameters)
            W->>W: Clear buffers
        end
        
        alt Episode ends
            W->>W: Update global episode counter
            W->>W: Update running reward
            W->>W: Reset environment
        end
    end
```

**A3C training process sequence diagram**

Sources: [contents/10_A3C/A3C_discrete_action.py:113-165](), [contents/10_A3C/A3C_continuous_action.py:120-172]()

## Key Hyperparameters

| Parameter | Description | Default Value | File Location |
|-----------|-------------|---------------|--------------|
| `N_WORKERS` | Number of parallel worker agents | CPU count | [A3C_discrete_action.py:26]() |
| `UPDATE_GLOBAL_ITER` | Steps before global update | 10 | [A3C_discrete_action.py:29]() |
| `GAMMA` | Discount factor | 0.9 | [A3C_discrete_action.py:30]() |
| `ENTROPY_BETA` | Entropy bonus coefficient | 0.001 (discrete), 0.01 (continuous) | [A3C_discrete_action.py:31](), [A3C_continuous_action.py:31]() |
| `LR_A` | Actor learning rate | 0.001 (discrete), 0.0001 (continuous) | [A3C_discrete_action.py:32](), [A3C_continuous_action.py:32]() |
| `LR_C` | Critic learning rate | 0.001 | [A3C_discrete_action.py:33](), [A3C_continuous_action.py:33]() |
| `MAX_GLOBAL_EP` | Maximum global episodes | 1000 (discrete), 2000 (continuous) | [A3C_discrete_action.py:27](), [A3C_continuous_action.py:27]() |
| `MAX_EP_STEP` | Maximum steps per episode | (not set for discrete), 200 (continuous) | [A3C_continuous_action.py:26]() |

Sources: [contents/10_A3C/A3C_discrete_action.py:23-35](), [contents/10_A3C/A3C_continuous_action.py:22-35]()

## Network Structure

Both implementations use a similar network architecture:

### Actor Network
- Input layer: State dimensions (`N_S`)
- Hidden layer: 200 neurons with ReLU6 activation
- Output layer: 
  - Discrete: `N_A` neurons with softmax (action probabilities)
  - Continuous: `N_A` neurons with tanh (mean) and `N_A` neurons with softplus (standard deviation)

### Critic Network
- Input layer: State dimensions (`N_S`)
- Hidden layer: 100 neurons with ReLU6 activation
- Output layer: 1 neuron (state value)

Sources: [contents/10_A3C/A3C_discrete_action.py:81-91](), [contents/10_A3C/A3C_continuous_action.py:89-100]()

## Advantage Calculation

A3C uses n-step returns to estimate the advantage function:

```mermaid
flowchart LR
    subgraph "Advantage Calculation"
        direction TB
        R["r_t + γr_{t+1} + ... + γ^{n-1}r_{t+n-1} + γ^n V(s_{t+n})"] -- "Subtract" --> V["V(s_t)"]
        V --> A["Advantage = R - V(s_t)"]
    end
```

**Advantage calculation process**

In code, this is implemented by:
1. Collecting a buffer of transitions 
2. Computing the final state value V(s') (or 0 if terminal)
3. Calculating n-step returns by iterating backwards through rewards
4. Computing advantages as the difference between returns and state values

Sources: [contents/10_A3C/A3C_discrete_action.py:130-139](), [contents/10_A3C/A3C_continuous_action.py:139-147]()

## Synchronization and Threading

A3C uses threading to create parallel workers:

1. A global network is created first
2. Multiple worker instances are created, each with a local network
3. Each worker runs on a separate thread
4. Workers periodically push gradients to update the global network
5. Workers pull updated parameters from the global network
6. A coordinator manages thread termination

This approach allows for efficient parallel data collection without the need for experience replay buffers, as the parallelism itself provides diverse, decorrelated experiences.

Sources: [contents/10_A3C/A3C_discrete_action.py:167-193](), [contents/10_A3C/A3C_continuous_action.py:174-201]()

## Implementation Examples

The repository provides two main A3C implementations:

1. **Discrete Action A3C** (`A3C_discrete_action.py`): Used for CartPole environment with two discrete actions.
2. **Continuous Action A3C** (`A3C_continuous_action.py`): Used for Pendulum environment with a continuous action range.

The primary differences are in:
- Policy output structure (probabilities vs. Gaussian parameters)
- Action selection method (sampling categorical vs. sampling Gaussian)
- Network architecture details (softmax vs. tanh/softplus)
- Environment-specific reward scaling

Sources: [contents/10_A3C/A3C_discrete_action.py](), [contents/10_A3C/A3C_continuous_action.py]()

---

# Page: Advanced A3C Implementations

# Advanced A3C Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/10_A3C/A3C_RNN.py](contents/10_A3C/A3C_RNN.py)
- [contents/10_A3C/A3C_distributed_tf.py](contents/10_A3C/A3C_distributed_tf.py)

</details>



This page documents advanced implementations of the Asynchronous Advantage Actor-Critic (A3C) algorithm in this repository. We focus on two specific variants: A3C with Recurrent Neural Networks (RNN) for handling sequential data and A3C with distributed TensorFlow for improved parallelization. For information about the basic A3C implementation, see [A3C: Asynchronous Advantage Actor-Critic](#2.3.2).

## Overview of Advanced A3C Variants

The repository provides two advanced implementations that extend the basic A3C algorithm:

1. **A3C with RNN** - Enhances A3C with recurrent connections to better handle temporal dependencies in environments
2. **Distributed A3C** - Leverages TensorFlow's distributed computing capabilities for improved parallel training

```mermaid
flowchart TD
    A["Basic A3C"] --> B["A3C with RNN"]
    A --> C["Distributed A3C"]
    
    B --> D["Sequential Processing"]
    B --> E["Temporal Dependencies"]
    
    C --> F["Parameter Servers"]
    C --> G["Worker Processes"]
    
    subgraph "Advanced Features"
        D
        E
        F
        G
    end
```

Sources: [contents/10_A3C/A3C_RNN.py:1-12](
), [contents/10_A3C/A3C_distributed_tf.py:1-8](
)

## A3C with RNN Implementation

The A3C with RNN implementation extends the standard A3C algorithm by incorporating recurrent neural networks to process sequential data and maintain temporal dependencies in policy generation. This is particularly useful for environments where historical information is important for decision making.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "ACNet with RNN"
        S["s (State Input)"] --> CL["RNN Cell Layer"]
        CL --> CO["Cell Output"]
        CO --> A["Actor Network"]
        CO --> C["Critic Network"]
        A --> MU["mu (Action Mean)"]
        A --> SIGMA["sigma (Action Variance)"]
        C --> V["v (State Value)"]
    end
    
    subgraph "Worker Process"
        W["Worker"] --> E["Environment"]
        E --> SB["State Buffer"]
        E --> AB["Action Buffer"]
        E --> RB["Reward Buffer"]
        SB --> UP["Update Global"]
        AB --> UP
        RB --> UP
        UP --> PG["Pull Global Parameters"]
    end
    
    subgraph "Global Network"
        GN["Global ACNet"]
    end
    
    UP --> GN
    GN --> PG
```

Sources: [contents/10_A3C/A3C_RNN.py:44-120](
)

### Key Components

1. **RNN-Enhanced Actor-Critic Network (`ACNet` class)**
   - The critic network uses a basic RNN cell to process sequential state information
   - The cell outputs are used by both the actor and critic networks
   - The actor outputs continuous action parameters (mean μ and standard deviation σ)
   - The critic outputs state value estimations

2. **State Management**
   - Maintains RNN state across time steps
   - Preserves cell state for updating the global network
   - Resets the RNN state at the beginning of each episode

3. **Action Generation**
   - Uses a normal distribution parameterized by the actor's outputs
   - Generates continuous actions for environments like Pendulum-v0

### Implementation Details

The core of the RNN implementation is in the `_build_net` method:

```python
def _build_net(self, scope):
    # The critic controls the RNN update
    s = tf.expand_dims(self.s, axis=1, name='timely_input')
    rnn_cell = tf.contrib.rnn.BasicRNNCell(cell_size)
    self.init_state = rnn_cell.zero_state(batch_size=1, dtype=tf.float32)
    outputs, self.final_state = tf.nn.dynamic_rnn(
        cell=rnn_cell, inputs=s, initial_state=self.init_state, time_major=True)
    cell_out = tf.reshape(outputs, [-1, cell_size], name='flatten_rnn_outputs')
    
    # Actor and critic networks use the RNN output
    # ...
```

Sources: [contents/10_A3C/A3C_RNN.py:89-109](
)

### Worker Process Flow

1. Initialize worker with environment and local network
2. For each episode:
   - Reset environment and RNN state
   - For each step:
     - Choose action using current state and RNN state
     - Execute action in environment
     - Store state, action, and reward in buffer
     - Update global network periodically or at episode end
     - Pull updated parameters from global network
     - Update RNN state

Sources: [contents/10_A3C/A3C_RNN.py:123-191](
)

## Distributed A3C Implementation

The distributed A3C implementation uses TensorFlow's distributed computing capabilities to parallelize training across multiple workers and parameter servers. This approach can significantly speed up training on multi-core systems or across multiple machines.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "TensorFlow Cluster"
        subgraph "Parameter Servers"
            PS1["PS Task 0"]
            PS2["PS Task 1"]
        end
        
        subgraph "Workers"
            W1["Worker Task 0"]
            W2["Worker Task 1"]
            W3["Worker Task 2"]
            W4["Worker Task 3"]
        end
    end
    
    subgraph "Global Network"
        GN["global_net"]
    end
    
    subgraph "Local Networks"
        LN1["local_ac0"]
        LN2["local_ac1"]
        LN3["local_ac2"]
        LN4["local_ac3"]
    end
    
    W1 --> LN1
    W2 --> LN2
    W3 --> LN3
    W4 --> LN4
    
    LN1 -- "update_a_op/update_c_op" --> GN
    LN2 -- "update_a_op/update_c_op" --> GN
    LN3 -- "update_a_op/update_c_op" --> GN
    LN4 -- "update_a_op/update_c_op" --> GN
    
    GN -- "pull_a_params_op/pull_c_params_op" --> LN1
    GN -- "pull_a_params_op/pull_c_params_op" --> LN2
    GN -- "pull_a_params_op/pull_c_params_op" --> LN3
    GN -- "pull_a_params_op/pull_c_params_op" --> LN4
    
    PS1 -- "Store Parameters" --> GN
    PS2 -- "Store Parameters" --> GN
```

Sources: [contents/10_A3C/A3C_distributed_tf.py:28-93](
), [contents/10_A3C/A3C_distributed_tf.py:96-182](
)

### Key Components

1. **TensorFlow Cluster Setup**
   - Parameter servers (`ps`): Store and update model parameters
   - Workers: Run the environment, collect experiences, and compute gradients

2. **Network Architecture**
   - Global network (`global_net`): Shared parameters across all workers
   - Local networks (`local_ac{n}`): Worker-specific networks for collecting experiences

3. **Synchronization Operations**
   - Push: Apply local gradients to global parameters
   - Pull: Copy global parameters to local network

### Implementation Details

The `ACNet` class in the distributed implementation is similar to the standard A3C but includes specific TensorFlow distributed operations:

```python
# For parameter servers
if job_name == 'ps':
    server.join()
# For workers
with tf.device(tf.train.replica_device_setter(
        worker_device="/job:worker/task:%d" % task_index,
        cluster=cluster)):
    # Global network definition
    
# Local network with sync operations
with tf.name_scope('sync'):
    with tf.name_scope('pull'):
        self.pull_a_params_op = [l_p.assign(g_p) for l_p, g_p in zip(self.a_params, global_net.a_params)]
        self.pull_c_params_op = [l_p.assign(g_p) for l_p, g_p in zip(self.c_params, global_net.c_params)]
    with tf.name_scope('push'):
        self.update_a_op = opt_a.apply_gradients(zip(self.a_grads, global_net.a_params), global_step=self.global_step)
        self.update_c_op = opt_c.apply_gradients(zip(self.c_grads, global_net.c_params))
```

Sources: [contents/10_A3C/A3C_distributed_tf.py:63-69](
), [contents/10_A3C/A3C_distributed_tf.py:103-116](
)

### Process Coordination

The distributed implementation uses multiprocessing to manage parameter servers and workers:

1. Create a shared global episode counter
2. Start parameter server and worker processes
3. Workers interact with environments and update the global network
4. Parameter servers maintain global parameters
5. Collect and visualize results

Sources: [contents/10_A3C/A3C_distributed_tf.py:184-206](
)

## Comparison of A3C Implementations

| Feature | Standard A3C | A3C with RNN | Distributed A3C |
|---------|-------------|--------------|-----------------|
| Network Structure | Feed-forward | Recurrent | Feed-forward |
| State Representation | Current state | Sequential states | Current state |
| Parallelization | Multi-threading | Multi-threading | Distributed TensorFlow |
| Action Space | Discrete/Continuous | Continuous | Discrete |
| Example Environment | Various | Pendulum-v0 | CartPole-v0 |
| Memory Requirements | Lower | Higher (RNN states) | Moderate |
| Training Speed | Moderate | Slower | Faster (with multiple machines) |

Sources: [contents/10_A3C/A3C_RNN.py:1-12](
), [contents/10_A3C/A3C_distributed_tf.py:1-8](
)

## Usage Considerations

### When to Use A3C with RNN

- For environments with partial observability
- When temporal dependencies are important
- For sequential decision-making tasks
- When the current state alone is insufficient for optimal decision-making

### When to Use Distributed A3C

- For faster training on multi-core systems
- When scaling across multiple machines
- For large-scale reinforcement learning problems
- When training time is a critical constraint

Sources: [contents/10_A3C/A3C_RNN.py:1-12](
), [contents/10_A3C/A3C_distributed_tf.py:1-8](
)

## Implementation Workflows

### A3C with RNN Workflow

```mermaid
sequenceDiagram
    participant Global as "Global Network"
    participant Worker as "Worker Process"
    participant Env as "Environment"
    
    Worker->>Worker: Initialize RNN state
    loop Episode
        Worker->>Env: Reset environment
        loop Step
            Worker->>Worker: Choose action based on state and RNN state
            Worker->>Env: Execute action
            Env->>Worker: Return next state, reward, done
            Worker->>Worker: Store transition in buffer
            
            alt Update condition
                Worker->>Worker: Calculate value targets
                Worker->>Global: Update global parameters
                Global->>Worker: Pull updated parameters
            end
            
            Worker->>Worker: Update RNN state
        end
    end
```

Sources: [contents/10_A3C/A3C_RNN.py:123-191](
)

### Distributed A3C Workflow

```mermaid
sequenceDiagram
    participant PS as "Parameter Servers"
    participant Global as "Global Network"
    participant Worker as "Worker Process"
    participant Env as "Environment"
    
    PS->>PS: Initialize server
    Worker->>Worker: Initialize worker and local network
    
    loop Episode
        Worker->>Env: Reset environment
        loop Step
            Worker->>Worker: Choose action
            Worker->>Env: Execute action
            Env->>Worker: Return next state, reward, done
            Worker->>Worker: Store transition in buffer
            
            alt Update condition
                Worker->>Worker: Calculate value targets
                Worker->>Global: Apply gradients
                Global->>PS: Store updated parameters
                PS->>Global: Provide parameters
                Global->>Worker: Pull updated parameters
            end
        end
    end
```

Sources: [contents/10_A3C/A3C_distributed_tf.py:96-182](
)

## Summary

The advanced A3C implementations extend the basic algorithm with:

1. **Recurrent connections** for handling temporal dependencies and sequential data
2. **Distributed computing** for improved parallelization and faster training

These implementations showcase how the core A3C algorithm can be adapted to different requirements and computational environments, making it a versatile approach for complex reinforcement learning tasks.

---

# Page: DDPG: Deep Deterministic Policy Gradient

# DDPG: Deep Deterministic Policy Gradient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py)

</details>



## Purpose and Scope

Deep Deterministic Policy Gradient (DDPG) is an actor-critic reinforcement learning algorithm designed for environments with continuous action spaces. This document explains the DDPG implementation in this repository, including its architecture, components, and usage examples.

DDPG addresses the limitation of traditional value-based methods like DQN which cannot be directly applied to continuous action spaces. For information about basic actor-critic methods, see [Actor-Critic Methods](#2.3.1).

## Algorithm Overview

DDPG combines ideas from Deep Q-Networks and policy gradient methods to learn deterministic policies in continuous action domains. It employs four neural networks: an actor, a critic, and target versions of each to stabilize training.

### DDPG Architecture

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        S["State s"] --> Actor["Actor μ(s|θμ)"]
        Actor --> A["Action a"]
        S --> Critic["Critic Q(s,a|θQ)"]
        A --> Critic
        Critic --> Q["Q-value"]
        
        S_["State s'"] --> TargetActor["Target Actor μ'(s|θμ')"]
        TargetActor --> A_["Next Action a'"]
        S_ --> TargetCritic["Target Critic Q'(s,a|θQ')"]
        A_ --> TargetCritic
        TargetCritic --> Q_["Next Q-value"]
    end
    
    subgraph "Learning Process"
        Q --> TD["TD Error = r + γQ' - Q"]
        Q_ --> TD
        TD --> CriticUpdate["Update Critic"]
        
        Critic --> PolicyGrad["∇aQ(s,a) * ∇θμ(s)"]
        PolicyGrad --> ActorUpdate["Update Actor"]
    end
    
    SoftUpdate["Soft Update: θ' ← τθ + (1-τ)θ'"]
    ActorUpdate --> SoftUpdate
    CriticUpdate --> SoftUpdate
```

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:43-106]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:111-173]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:35-111]()

## Implementation Variations

The repository contains three implementations of DDPG, each with different design approaches:

### Implementation Structure Comparison

| Implementation | Actor-Critic Structure | Target Network Update | Optimization Focus |
|----------------|----------------------|---------------------|------------------|
| `DDPG.py` | Separate classes | Soft/hard replacement options | Clarity and flexibility |
| `DDPG_update.py` | Single DDPG class | Soft replacement only | Compact code |
| `DDPG_update2.py` | Single DDPG class | ExponentialMovingAverage | Performance (20% speedup) |

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py:1-15]()

## Key Components

### Actor Network

The actor outputs deterministic actions for a given state and is trained to maximize expected Q-values.

```mermaid
graph LR
    S["State Input"] --> FC1["_build_a: Dense Layer (30 units)"]
    FC1 --> ReLU["ReLU Activation"]
    ReLU --> FC2["Dense Layer (a_dim units)"]
    FC2 --> Tanh["Tanh Activation"]
    Tanh --> Scale["Scale to action_bound"]
    Scale --> A["Action Output"]
```

The actor network is defined in `_build_a` (or `_build_net` in `DDPG.py`). It receives state as input and outputs actions scaled to the action bounds of the environment.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:69-80]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:98-102]()

### Critic Network

The critic evaluates state-action pairs by estimating Q-values, training to minimize temporal difference error.

```mermaid
graph LR
    S["State Input"] --> WS["_build_c: State Weights w1_s"]
    A["Action Input"] --> WA["Action Weights w1_a"]
    WS --> Add["Addition + Bias b1"]
    WA --> Add
    Add --> ReLU["ReLU Activation"]
    ReLU --> FC["Dense Layer (1 unit)"]
    FC --> Q["Q-value Output"]
```

The critic network is defined in `_build_c` (or `_build_net` in `DDPG.py`). A key design feature is that state and action are processed separately before combination, allowing the network to better model their interaction.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:150-164]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:104-111]()

### Experience Replay

DDPG stores transitions in a replay buffer to break correlations between consecutive training samples.

```mermaid
graph TD
    subgraph "Memory Class"
        Store["store_transition(s,a,r,s')"]
        Sample["sample(batch_size)"]
        Buffer["data: MEMORY_CAPACITY × (s_dim*2+a_dim+1)"]
    end
    
    Env["Environment Step"] --> |"s,a,r,s'"|Store
    Store --> Buffer
    Buffer --> Sample
    Sample --> |"Random Batch"|Learn["learn()"]
    Learn --> Critic["Critic update"]
    Learn --> Actor["Actor update"]
```

The `Memory` class (in `DDPG.py`) or the memory buffer within the `DDPG` class (in other implementations) handles experience storage and batch sampling.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:178-193]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:37,92-96]()

### Target Networks

Target networks are slowly-updated copies of the actor and critic, used to compute stable training targets.

```mermaid
graph TD
    subgraph "Target Network Updates"
        SoftUpdate["soft_replace"]
        HardUpdate["hard_replace"]
        EMA["ExponentialMovingAverage"]
    end
    
    ANet["Actor Network θμ"] --> |"DDPG.py"|SoftUpdate
    ANet --> |"DDPG.py"|HardUpdate
    ANet --> |"DDPG_update2.py"|EMA
    
    CNet["Critic Network θQ"] --> |"DDPG.py"|SoftUpdate
    CNet --> |"DDPG.py"|HardUpdate
    CNet --> |"DDPG_update2.py"|EMA
    
    SoftUpdate --> TANet["Target Actor θμ'"]
    HardUpdate --> TANet
    EMA --> TANet
    
    SoftUpdate --> TCNet["Target Critic θQ'"]
    HardUpdate --> TCNet
    EMA --> TCNet
```

The repository implements three methods for target network updates:
1. Soft replacement: weighted average of networks (`τ * θ + (1-τ) * θ'`)
2. Hard replacement: periodic copying of networks
3. ExponentialMovingAverage: TensorFlow's optimized implementation (fastest)

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:62-67,85-90,144-148]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:62-63,80]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py:56-63]()

### Exploration Strategy

DDPG uses Gaussian noise added to the deterministic actions to encourage exploration.

```mermaid
graph LR
    S["State s"] --> ChooseAction["choose_action(s)"]
    ChooseAction --> DeterministicA["Deterministic Action a"]
    Noise["Gaussian Noise ~ N(0,var)"] --> AddNoise["np.random.normal(a,var)"]
    DeterministicA --> AddNoise
    AddNoise --> ClippedA["np.clip(a+noise, -2, 2)"]
    ClippedA --> Environment["env.step(a)"]
    var["var *= 0.9995"] --> |"Noise Decay"|Noise
```

The noise parameter `var` starts high to encourage exploration and decays over time as the agent learns more about the environment.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:242-248]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:136-142]()

## Training Process

The training loop for DDPG follows these steps:

```mermaid
graph TD
    Start["Initialize DDPG Agent"] --> Episode["for i in range(MAX_EPISODES)"]
    Episode --> Reset["s = env.reset()"]
    Reset --> Steps["for j in range(MAX_EP_STEPS)"]
    Steps --> Action["a = choose_action(s)"]
    Action --> Noise["Add exploration noise"]
    Noise --> Step["s_, r, done, info = env.step(a)"]
    Step --> Store["store_transition(s,a,r/10,s_)"]
    Store --> CheckMemory["Memory filled?"]
    CheckMemory --> |"Yes"|DecayVar["var *= 0.9995"]
    DecayVar --> Sample["Sample batch from memory"]
    Sample --> Update["Update networks"]
    CheckMemory --> |"No"|NextStep["s = s_"]
    Update --> NextStep
    NextStep --> Steps
```

The agent gradually improves by repeatedly:
1. Selecting actions according to current policy
2. Adding noise for exploration
3. Storing experiences
4. Learning from random batches of past experiences

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:230-266]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:127-150]()

## Hyperparameters

The DDPG implementation uses these key hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| `MAX_EPISODES` | 200 | Maximum number of training episodes |
| `MAX_EP_STEPS` | 200 | Maximum steps per episode |
| `LR_A` | 0.001 | Learning rate for actor |
| `LR_C` | 0.001/0.002 | Learning rate for critic |
| `GAMMA` | 0.9 | Reward discount factor |
| `TAU` | 0.01 | Soft replacement factor |
| `MEMORY_CAPACITY` | 10000 | Size of replay buffer |
| `BATCH_SIZE` | 32 | Number of transitions per update |

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:22-38]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:19-32]()

## Usage Example: Pendulum-v0

All three implementations include an example of solving the Pendulum-v0 environment from OpenAI Gym. This environment requires applying appropriate torque to keep a pendulum upright.

### Code Structure Overview

```mermaid
graph TD
    DDPG["DDPG Class"] --> Actor["Actor Component"]
    DDPG --> Critic["Critic Component"]
    DDPG --> Memory["Experience Replay"]
    DDPG --> learn["learn() Method"]
    DDPG --> choose_action["choose_action() Method"]
    
    TrainingLoop["Training Loop"] --> DDPG
    TrainingLoop --> Environment["OpenAI Gym Environment"]
    
    Environment --> |"State, Reward"|TrainingLoop
    TrainingLoop --> |"Action"|Environment
    TrainingLoop --> |"Transitions"|Memory
    Memory --> |"Batches"|learn
```

This environment is well-suited for DDPG because it has:
1. A continuous action space (torque applied to pendulum)
2. Continuous state space (angle and angular velocity)
3. Clear reward signal (keeping pendulum upright)

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:196-209]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:115-123]()

## Related Algorithms

DDPG is part of the actor-critic family of reinforcement learning algorithms in this repository:

| Algorithm | Key Difference from DDPG |
|-----------|--------------------------|
| Basic Actor-Critic ([#2.3.1](#2.3.1)) | Uses stochastic policy, no experience replay or target networks |
| A3C ([#2.3.2](#2.3.2)) | Asynchronous parallel workers, advantage function, on-policy |
| PPO ([#2.3.5](#2.3.5)) | Trust region constraint, clipped surrogate objective, on-policy |

DDPG is particularly well-suited for continuous control tasks in robotics, autonomous vehicles, and other domains with real-valued action spaces.

---

# Page: PPO: Proximal Policy Optimization

# PPO: Proximal Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/12_Proximal_Policy_Optimization/simply_PPO.py](contents/12_Proximal_Policy_Optimization/simply_PPO.py)

</details>



## Purpose and Scope

This page documents the Proximal Policy Optimization (PPO) implementation in the repository. PPO is an advanced policy gradient method that balances the tradeoff between sample efficiency and implementation simplicity. This implementation focuses on the single-thread version of PPO using the clipped surrogate objective function. For the distributed version of PPO, see [Distributed PPO](#2.3.6).

## Algorithm Overview

Proximal Policy Optimization is a policy gradient method introduced by OpenAI that improves upon Trust Region Policy Optimization (TRPO) by using a clipped surrogate objective function. PPO aims to prevent too large policy updates while being computationally simpler than TRPO.

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        A["Collect experience using\ncurrent policy π"] --> B["Calculate advantages"]
        B --> C["Compute surrogate objective\nwith clipping"]
        C --> D["Update policy (Actor) and\nvalue function (Critic)"]
        D --> A
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:35-123]()

### Key Features

- **Actor-Critic Architecture**: Uses separate networks for policy (actor) and value function (critic)
- **Clipped Surrogate Objective**: Limits policy updates to prevent instability
- **KL Divergence Penalty Option**: Alternative approach with adaptive penalty coefficient 
- **Sample Efficiency**: More efficient than standard policy gradient methods

## Implementation Details

The implementation in this repository uses TensorFlow to create the neural networks for both the actor and critic components.

```mermaid
flowchart LR
    subgraph "PPO Architecture"
        S["State Input"] --> AC["Actor Network\n(Policy π)"]
        S --> CR["Critic Network\n(Value Function V)"]
        AC --> P["Normal Distribution\n(μ, σ)"]
        P --> A["Action Sampling"]
        CR --> V["State Value"]
        
        subgraph "Training"
            AD["Advantage\nCalculation"]
            SO["Surrogate\nObjective"]
            CL["Clipping\nConstraint"]
        end
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:41-74]()

### PPO Class Structure

The PPO implementation is contained in a single class `PPO` that handles both the actor and critic networks:

| Component | Description |
|-----------|-------------|
| **Actor Network** | Creates a policy distribution (Normal) with mean and standard deviation |
| **Critic Network** | Estimates the value function of states |
| **Surrogate Loss** | Implements the clipped objective function |
| **Action Sampling** | Selects actions according to the current policy |
| **Advantage Calculation** | Computes advantage estimates for policy updates |

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:35-123]()

### Actor Network

The actor network outputs a normal distribution parametrized by mean (μ) and standard deviation (σ):

```mermaid
flowchart LR
    subgraph "Actor Network"
        I["Input Layer\n(State)"] --> H["Hidden Layer\n100 units, ReLU"]
        H --> M["Mean Layer\n(tanh activation × 2)"]
        H --> S["Std Dev Layer\n(softplus activation)"]
        M --> D["Normal\nDistribution"]
        S --> D
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:106-113]()

### Critic Network

The critic network estimates the value function:

```mermaid
flowchart LR
    subgraph "Critic Network"
        I["Input Layer\n(State)"] --> H["Hidden Layer\n100 units, ReLU"]
        H --> V["Value Output\n(Linear activation)"]
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:42-48]()

## Clipped Surrogate Objective

PPO's key innovation is the clipped surrogate objective, which prevents too large policy updates:

```mermaid
flowchart TD
    subgraph "Clipped Surrogate Objective"
        R["Policy Ratio\nπ_new(a|s) / π_old(a|s)"] --> SR["Surrogate\nObjective: ratio × advantage"]
        R --> CR["Clipped Ratio\nclip(ratio, 1-ε, 1+ε) × advantage"]
        SR --> M["Minimum of\nSurrogate and Clipped"]
        CR --> M
        M --> L["Final Loss\n-mean(minimum)"]
    end
```

In the implementation, the clipping parameter ε is set to 0.2, which is the recommended value from the original PPO paper.

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:70-73]()

## Training Process

The training process involves collecting experience, calculating advantages, and updating both the actor and critic networks:

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        I["Initialize Environment"] --> C["Collect Experience\nwith Current Policy"]
        C --> B["Compute Discounted\nRewards"]
        B --> A["Calculate Advantages"]
        A --> UP["Update Policy\nMultiple Steps"]
        UP --> UV["Update Value Function\nMultiple Steps"]
        UV --> C
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:128-160]()

### Key Implementation Details

1. **Policy Update**:
   - For the clipping method, the policy is updated for `A_UPDATE_STEPS` (10) iterations
   - For the KL penalty method, updates are stopped early if KL divergence exceeds 4× the target

2. **Value Function Update**:
   - The critic is updated for `C_UPDATE_STEPS` (10) iterations
   - Uses mean squared error loss against discounted rewards

3. **Advantage Calculation**:
   - Uses Generalized Advantage Estimation (GAE)
   - Discounts rewards from the end of each batch

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:82-104](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:143-153]()

## Configuration Parameters

The implementation has several configurable parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `EP_MAX` | 1000 | Maximum episodes |
| `EP_LEN` | 200 | Maximum steps per episode |
| `GAMMA` | 0.9 | Discount factor for future rewards |
| `A_LR` | 0.0001 | Actor learning rate |
| `C_LR` | 0.0002 | Critic learning rate |
| `BATCH` | 32 | Batch size for updates |
| `A_UPDATE_STEPS` | 10 | Number of actor update iterations |
| `C_UPDATE_STEPS` | 10 | Number of critic update iterations |
| `METHOD` | clip, ε=0.2 | Objective method (clip or KL penalty) |

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:20-32]()

## Example Usage

The implementation includes a complete example using the Pendulum-v0 environment from OpenAI Gym:

1. The environment state has 3 dimensions and the action space is 1-dimensional
2. Actions are clipped to the range [-2, 2]
3. Rewards are normalized to improve training stability
4. Performance is tracked using a moving average of episode rewards

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:124-163]()

## Implementation Notes

1. **Two Optimization Methods**:
   - The code supports both clipped surrogate objective and KL penalty methods
   - The clipped method is selected by default as it performs better

2. **Advantage Normalization**:
   - The code includes a commented line for advantage normalization
   - This can sometimes improve training stability but is not used by default

3. **Numerical Stability**:
   - A small epsilon (1e-5) is added to the denominator when calculating the policy ratio
   - KL divergence penalty has a clipping mechanism to prevent explosion

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:29-32](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:63](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:99]()

## Relations to Other Algorithms

PPO builds upon previous policy gradient methods and offers several advantages:

- Compared to vanilla Policy Gradient (see [Policy-Based Methods](#2.3)), PPO is more sample-efficient
- Compared to TRPO, PPO is simpler to implement and tune
- Compared to Actor-Critic methods (see [Actor-Critic Methods](#2.3.1)), PPO has better stability in learning
- Unlike DDPG (see [DDPG: Deep Deterministic Policy Gradient](#2.3.4)), PPO can handle both continuous and discrete action spaces

PPO represents one of the most popular and successful policy gradient algorithms in modern reinforcement learning, striking a good balance between simplicity, performance, and stability.

---

# Page: Distributed PPO

# Distributed PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/12_Proximal_Policy_Optimization/DPPO.py](contents/12_Proximal_Policy_Optimization/DPPO.py)
- [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py](contents/12_Proximal_Policy_Optimization/discrete_DPPO.py)
- [experiments/Robot_arm/DPPO.py](experiments/Robot_arm/DPPO.py)

</details>



## Purpose and Overview

This document describes the Distributed Proximal Policy Optimization (DPPO) implementation in this codebase. DPPO extends the standard PPO algorithm (covered in [PPO: Proximal Policy Optimization](#2.3.5)) by distributing data collection across multiple parallel workers while centralizing policy updates, improving sample efficiency and training speed. The implementation follows design principles from DeepMind's DPPO paper: "Emergence of Locomotion Behaviours in Rich Environments."

## System Architecture

DPPO uses a distributed architecture with multiple worker processes that collect experience in parallel, while a central process updates the policy. This approach helps gather diverse experiences efficiently and speeds up training.

```mermaid
graph TD
    subgraph "Global Components"
        GPPO["Global PPO Network"]
        QUEUE["Experience Queue"]
        UPDATES["Update Thread"]
    end
    
    subgraph "Synchronization"
        UE["UPDATE_EVENT"]
        RE["ROLLING_EVENT"]
        COORD["Coordinator"]
    end
    
    subgraph "Workers"
        W1["Worker 1"]
        W2["Worker 2"]
        W3["Worker 3"]
        W4["Worker 4"]
    end
    
    W1 -->|"Put data"| QUEUE
    W2 -->|"Put data"| QUEUE
    W3 -->|"Put data"| QUEUE
    W4 -->|"Put data"| QUEUE
    
    QUEUE -->|"Get batched data"| UPDATES
    UPDATES -->|"Update network"| GPPO
    
    GPPO -->|"Share policy"| W1
    GPPO -->|"Share policy"| W2
    GPPO -->|"Share policy"| W3
    GPPO -->|"Share policy"| W4
    
    UE -->|"Signal update"| UPDATES
    RE -->|"Signal collection"| W1
    RE -->|"Signal collection"| W2
    RE -->|"Signal collection"| W3
    RE -->|"Signal collection"| W4
    
    COORD -->|"Manage threads"| W1
    COORD -->|"Manage threads"| W2
    COORD -->|"Manage threads"| W3
    COORD -->|"Manage threads"| W4
    COORD -->|"Manage threads"| UPDATES
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:155-173](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:168-186]()

## Core Components

### PPO Network

The implementation maintains a global PPO network that is shared by all workers. This network has:

1. **Actor Network**: Produces action probabilities (for discrete actions) or action distribution parameters (for continuous actions)
2. **Critic Network**: Estimates the value function for advantage calculation

```mermaid
graph TD
    subgraph "PPO Network Class"
        S["State Input (tfs)"]
        
        subgraph "Actor Network"
            A1["Dense Layer (200 units)"]
            A2["Action Output"]
            PI["Policy Distribution (pi)"]
            OLDPI["Old Policy (oldpi)"]
        end
        
        subgraph "Critic Network"
            C1["Dense Layer (100 units)"]
            V["Value Output (v)"]
        end
        
        S --> A1
        S --> C1
        A1 --> A2
        A2 --> PI
        C1 --> V
        
        ADV["Advantage Calculation"]
        DR["Discounted Rewards (tfdc_r)"]
        DR --> ADV
        V --> ADV
        
        LOSS["PPO Loss Calculation"]
        PI --> LOSS
        OLDPI --> LOSS
        ADV --> LOSS
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:35-100](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:38-106]()

### Worker Threads

Each worker operates independently with its own copy of the environment but shares the global policy:

1. Collects experiences by interacting with the environment
2. Computes discounted rewards and advantages
3. Puts collected data in a shared queue
4. Synchronizes with other workers via events

### Synchronization Mechanism

The implementation uses threading events to coordinate workers and updates:

- **UPDATE_EVENT**: When set, triggers the PPO update thread to start processing collected data
- **ROLLING_EVENT**: When set, allows workers to collect experience; when cleared, workers wait
- **QUEUE**: Thread-safe queue where workers deposit collected transitions
- **COORDINATOR**: TensorFlow coordinator that manages thread execution and termination

## Implementation Details

### PPO Algorithm Implementation

The PPO implementation uses the clipped surrogate objective function as described in the original PPO paper:

```
Loss = -min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where:
- `ratio` is the probability ratio between new and old policies
- `advantage` is the advantage estimation
- `ε` is the clipping parameter (default: 0.2)

For continuous action spaces, the policy is modeled using a Normal distribution:

```python
mu = 2 * tf.layers.dense(l1, A_DIM, tf.nn.tanh, trainable=trainable)
sigma = tf.layers.dense(l1, A_DIM, tf.nn.softplus, trainable=trainable)
norm_dist = tf.distributions.Normal(loc=mu, scale=sigma)
```

For discrete action spaces, the policy uses a softmax distribution:

```python
a_prob = tf.layers.dense(l_a, A_DIM, tf.nn.softmax, trainable=trainable)
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:59-71](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:61-69]()

### Distributed Data Collection

The data collection process is parallelized across multiple worker threads:

1. Each worker interacts with its own copy of the environment
2. Workers collect state, action, and reward data into local buffers
3. Once a minimum batch size is reached, data is sent to the central queue
4. The update thread processes the combined data from all workers

A global counter (`GLOBAL_UPDATE_COUNTER`) tracks the total transitions collected across all workers to determine when to trigger an update.

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:103-159](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:109-164]()

### Update Mechanism

The update thread handles policy training:

1. Waits for the `UPDATE_EVENT` to be set
2. Copies current policy to old policy
3. Collects all data from the queue
4. Calculates advantages
5. Performs multiple optimization steps on actor and critic networks
6. Signals workers to resume data collection

```python
# PPO update loop (simplified)
def update(self):
    while not COORD.should_stop():
        UPDATE_EVENT.wait()                     # wait for data
        self.sess.run(self.update_oldpi_op)     # copy pi to old pi
        data = [QUEUE.get() for _ in range(QUEUE.qsize())]  # collect data
        data = np.vstack(data)
        s, a, r = data[:, :S_DIM], data[:, S_DIM: S_DIM + A_DIM], data[:, -1:]
        adv = self.sess.run(self.advantage, {self.tfs: s, self.tfdc_r: r})
        
        # Multiple update iterations
        for _ in range(UPDATE_STEP):
            self.sess.run(self.atrain_op, {self.tfs: s, self.tfa: a, self.tfadv: adv})
            self.sess.run(self.ctrain_op, {self.tfs: s, self.tfdc_r: r})
            
        UPDATE_EVENT.clear()        # update finished
        ROLLING_EVENT.set()         # allow workers to continue
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:67-90](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:74-89]()

## Workflow Diagram

The following diagram illustrates the execution flow of DPPO:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Worker1 as Worker 1
    participant Worker2 as Worker 2
    participant UpdateThread as Update Thread
    participant Queue as Experience Queue
    participant PPO as Global PPO
    
    Main->>PPO: Initialize network
    Main->>Worker1: Create and start
    Main->>Worker2: Create and start
    Main->>UpdateThread: Create and start
    
    loop Until max episodes
        Worker1->>Worker1: Collect experience
        Worker2->>Worker2: Collect experience
        
        Worker1->>Queue: Put data
        Worker2->>Queue: Put data
        
        Worker1-->>UpdateThread: Signal update (if batch size reached)
        Worker2-->>UpdateThread: Signal update (if batch size reached)
        
        UpdateThread->>Queue: Get all data
        UpdateThread->>PPO: Update policy
        
        UpdateThread-->>Worker1: Signal continue collection
        UpdateThread-->>Worker2: Signal continue collection
    end
    
    Main->>Worker1: Join thread
    Main->>Worker2: Join thread
    Main->>UpdateThread: Join thread
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:154-183](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:167-186]()

## Configuration Parameters

The DPPO implementation includes several configurable parameters:

| Parameter | Description | Default Value | Location |
|-----------|-------------|---------------|----------|
| `EP_MAX` | Maximum number of episodes | 1000 | [DPPO.py:22]() |
| `EP_LEN` | Maximum length of each episode | 200 | [DPPO.py:23]() |
| `N_WORKER` | Number of parallel workers | 4 | [DPPO.py:24]() |
| `GAMMA` | Discount factor for future rewards | 0.9 | [DPPO.py:25]() |
| `A_LR` | Learning rate for actor network | 0.0001 | [DPPO.py:26]() |
| `C_LR` | Learning rate for critic network | 0.0002 | [DPPO.py:27]() |
| `MIN_BATCH_SIZE` | Minimum transitions before update | 64 | [DPPO.py:28]() |
| `UPDATE_STEP` | Number of optimization steps per update | 10 | [DPPO.py:29]() |
| `EPSILON` | Clipping parameter for PPO objective | 0.2 | [DPPO.py:30]() |

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:22-31](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:22-31]()

## Variants

### Continuous Action Space DPPO

The primary DPPO implementation ([DPPO.py]()) works with continuous action spaces:
- Uses Normal distribution to model policy
- Tested with the Pendulum-v0 environment
- Clips action values to specified bounds
- Normalizes rewards for stability

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py]()

### Discrete Action Space DPPO

A separate implementation ([discrete_DPPO.py]()) handles discrete action spaces:
- Uses softmax distribution to model policy
- Tested with the CartPole-v0 environment
- Includes reward shaping for the CartPole environment
- Handles episode termination conditions differently

Sources: [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py]()

### Robot Arm DPPO

An additional variant is implemented for a robot arm environment:
- Similar to the continuous action space implementation
- Modified for the custom robot arm environment
- Uses a different reward scaling approach
- Includes visualization at a specific frame rate

Sources: [experiments/Robot_arm/DPPO.py]()

## Performance Considerations

When using DPPO, consider the following performance factors:

1. **Worker Count**: Increasing `N_WORKER` can speed up data collection but increases computational resources.

2. **Batch Size**: The `MIN_BATCH_SIZE` parameter controls the minimum number of transitions before triggering an update. Larger batch sizes provide more stable updates but slower iteration.

3. **Update Steps**: `UPDATE_STEP` determines how many optimization steps to perform on each batch. More steps can extract more information from each batch but may lead to overfitting.

4. **Synchronization Overhead**: The synchronization between workers adds some overhead, which becomes more significant with more workers.

## Usage Example

To use DPPO in a new environment, you would typically:

1. Initialize the global PPO network
2. Set up events and coordination mechanisms
3. Create and start worker threads
4. Start the update thread
5. Wait for training to complete
6. Evaluate the trained policy

The implementation handles most of these steps in the main block.

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:154-183](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:167-186]()

---

# Page: Exploration Techniques

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



## Introduction

This page explains exploration techniques in reinforcement learning (RL), focusing on implementations in this repository. Exploration is the process by which RL agents discover effective strategies by trying different actions, rather than always exploiting what they currently believe is optimal. The repository implements both basic exploration methods (like epsilon-greedy) and advanced techniques (such as curiosity-driven exploration).

For information about the RL algorithms that use these exploration techniques, see [Core Reinforcement Learning Algorithms](#2).

## The Exploration-Exploitation Dilemma

In reinforcement learning, agents must balance between exploring new actions that might lead to better rewards and exploiting known actions that yield high rewards. This fundamental trade-off is known as the exploration-exploitation dilemma.

**Exploration-Exploitation Trade-off**
```mermaid
graph TD
    Agent["Agent"] --> ActionSelection["Action Selection"]
    ActionSelection --> Exploitation["Exploitation"]
    ActionSelection --> Exploration["Exploration"]
    Exploitation --> BestAction["Choose best known action"]
    Exploration --> RandomAction["Choose action to gather information"]
    BestAction --> Environment["Environment"]
    RandomAction --> Environment
    Environment --> Reward["Reward"]
    Reward --> Agent
```

Sources: None (conceptual diagram)

## Traditional Exploration Techniques

### Epsilon-Greedy Strategy

The epsilon-greedy strategy involves choosing the best-known action with probability 1-ε and a random action with probability ε. Several algorithms in the repository use this approach:

- Q-Learning (`contents/2_Q_Learning_maze`)
- SARSA (`contents/3_Sarsa_maze`)
- DQN (`contents/5_Deep_Q_Network`)

The implementation typically involves a simple conditional statement checking against a random value:

```python
if np.random.uniform() < epsilon:  # explore
    action = choose_random_action()
else:  # exploit
    action = choose_best_action()
```

### Noise-Based Exploration

For continuous action spaces, adding noise to actions is a common exploration strategy. The DDPG algorithm (`contents/9_Deep_Deterministic_Policy_Gradient_DDPG`) uses Ornstein-Uhlenbeck noise to perturb actions:

```python
# Action with noise for exploration
action = actor.choose_action(s) + exploration_noise()
```

**Taxonomy of Exploration Methods**
```mermaid
graph TD
    ExplorationMethods["Exploration Methods"] --> Traditional["Traditional Methods"]
    ExplorationMethods --> IntrinsicMotivation["Intrinsic Motivation"]
    
    Traditional --> EpsilonGreedy["Epsilon-Greedy (Q-Learning, SARSA, DQN)"]
    Traditional --> ActionNoise["Action Noise (DDPG)"]
    Traditional --> ParameterNoise["Parameter Noise"]
    
    IntrinsicMotivation --> CuriosityDriven["Curiosity-Driven"]
    IntrinsicMotivation --> CountBased["Count-Based"]
    
    CuriosityDriven --> CuriosityModel["Curiosity Model"]
    CuriosityDriven --> RND["Random Network Distillation"]
    
    CuriosityModel --> ForwardModel["Forward Dynamics Model"]
    CuriosityModel --> InverseModel["Inverse Dynamics Model"]
    
    RND --> FeaturePrediction["Feature Prediction"]
```

Sources:
- contents/2_Q_Learning_maze
- contents/3_Sarsa_maze
- contents/5_Deep_Q_Network
- contents/9_Deep_Deterministic_Policy_Gradient_DDPG
- contents/Curiosity_Model/

## Advanced Exploration Techniques

### Curiosity-Driven Exploration

Curiosity-driven exploration generates intrinsic rewards based on the agent's surprise or prediction error. This approach encourages the agent to explore states where it has high uncertainty.

The repository implements this technique in the `contents/Curiosity_Model/` directory. The model uses the difference between predicted and actual next states to generate intrinsic motivation rewards.

**Curiosity Model Architecture**
```mermaid
graph TD
    State["State (s)"] --> FeatureEncoder["Feature Encoder φ(s)"]
    Action["Action (a)"] --> ForwardModel["Forward Dynamics Model"]
    FeatureEncoder --> Features["State Features"]
    Features --> ForwardModel
    ForwardModel --> PredictedFeatures["Predicted Next State Features"]
    NextState["Next State (s')"] --> FeatureEncoder2["Feature Encoder φ(s')"]
    FeatureEncoder2 --> ActualFeatures["Actual Next State Features"]
    PredictedFeatures --> PredictionError["Prediction Error ||φ(s') - f(φ(s),a)||²"]
    ActualFeatures --> PredictionError
    PredictionError --> IntrinsicReward["Intrinsic Reward (r_int)"]
    ExternalReward["External Reward (r_ext)"] --> TotalReward["Total Reward = r_ext + β·r_int"]
    IntrinsicReward --> TotalReward
```

Sources: contents/Curiosity_Model/

### Random Network Distillation (RND)

Random Network Distillation is an exploration technique that also uses prediction error, but with a different approach. Rather than predicting the next state, RND tries to predict the output of a fixed, randomly initialized neural network.

The implementation is in `contents/Curiosity_Model/Random_Network_Distillation.py`.

**Random Network Distillation Architecture**
```mermaid
graph TD
    State["State (s)"] --> FixedNetwork["Fixed Random Network (target)"]
    State --> TrainableNetwork["Trainable Network (predictor)"]
    FixedNetwork --> TargetFeatures["Target Features f_target(s)"]
    TrainableNetwork --> PredictedFeatures["Predicted Features f_predictor(s)"]
    TargetFeatures --> PredictionError["Prediction Error ||f_target(s) - f_predictor(s)||²"]
    PredictedFeatures --> PredictionError
    PredictionError --> IntrinsicReward["Intrinsic Reward (r_int)"]
    ExternalReward["External Reward (r_ext)"] --> TotalReward["Total Reward = r_ext + β·r_int"]
    IntrinsicReward --> TotalReward
```

Sources: contents/Curiosity_Model/Random_Network_Distillation.py

## Integration with RL Algorithms

The exploration techniques can be integrated with various RL algorithms in the repository. The following diagram shows how exploration strategies connect to the core RL process:

**Integration with RL Algorithms**
```mermaid
graph TD
    State["State (s)"] --> Agent["RL Agent"]
    Agent --> ActionSelection["Action Selection"]
    ExplorationStrategy["Exploration Strategy"] --> ActionSelection
    ActionSelection --> Action["Action (a)"]
    Action --> Environment["Environment"]
    Environment --> NextState["Next State (s')"]
    Environment --> ExternalReward["External Reward (r_ext)"]
    NextState --> Agent
    NextState --> ExplorationStrategy
    ExplorationStrategy --> IntrinsicReward["Intrinsic Reward (r_int)"]
    IntrinsicReward --> TotalReward["Total Reward"]
    ExternalReward --> TotalReward
    TotalReward --> Agent
```

Sources:
- contents/5_Deep_Q_Network
- contents/9_Deep_Deterministic_Policy_Gradient_DDPG
- contents/10_A3C
- contents/Curiosity_Model/

## Implementation Details

### Epsilon-Greedy Implementation

In the repository, epsilon-greedy is implemented in various ways depending on the algorithm:

- In Q-Learning and SARSA, it's typically implemented with a fixed epsilon value.
- In DQN implementations, epsilon often decays over time to gradually shift from exploration to exploitation:

```python
# DQN with epsilon decay
epsilon = max(epsilon_min, epsilon * epsilon_decay)
```

### Curiosity-Driven Exploration Implementation

The Curiosity Model consists of these key components:

1. **Feature Encoder**: Extracts features from states
2. **Forward Dynamics Model**: Predicts the next state features
3. **Prediction Error Calculator**: Computes the intrinsic reward

```python
# Pseudocode for curiosity-based intrinsic reward
state_features = feature_encoder(state)
next_state_features = feature_encoder(next_state)
predicted_next_features = forward_model(state_features, action)
prediction_error = mse(predicted_next_features, next_state_features)
intrinsic_reward = prediction_error
total_reward = extrinsic_reward + beta * intrinsic_reward
```

### Random Network Distillation Implementation

The RND implementation includes:

1. **Fixed Random Network**: A randomly initialized network that's not trained
2. **Trainable Network**: A network trained to predict the output of the fixed network
3. **Prediction Error**: Used to generate intrinsic rewards

```python
# Pseudocode for RND intrinsic reward
target_features = fixed_network(state)
predicted_features = trainable_network(state)
prediction_error = mse(predicted_features, target_features)
intrinsic_reward = prediction_error
total_reward = extrinsic_reward + beta * intrinsic_reward
```

## Comparison of Exploration Techniques

| Technique | Advantages | Disadvantages | Best Use Cases | Implementation |
|-----------|------------|---------------|---------------|----------------|
| Epsilon-Greedy | Simple, low computation | Undirected exploration | Discrete action spaces, simple environments | Q-Learning, SARSA, DQN |
| Action Noise | Works in continuous spaces | May require tuning noise parameters | Continuous control tasks | DDPG |
| Curiosity Model | Directed exploration towards uncertainty | Computationally intensive | Sparse reward environments | contents/Curiosity_Model/ |
| RND | Simpler than full dynamics models | Still computationally intensive | Hard exploration problems | contents/Curiosity_Model/Random_Network_Distillation.py |

## Performance Considerations

When implementing exploration techniques, consider:

1. **Exploration-Exploitation Balance**: A proper balance is crucial. Too much exploration wastes time, while too little leads to suboptimal policies.

2. **Computational Overhead**: Intrinsic motivation methods require additional neural networks, increasing computational cost.

3. **Reward Scale**: Properly scaling intrinsic rewards relative to external rewards is important:
```python
total_reward = external_reward + beta * intrinsic_reward
```

4. **Noisy-TV Problem**: Agents can get stuck in states that generate high intrinsic rewards but don't help solve the task, like a TV showing random static.

## Summary

The repository implements a range of exploration techniques from basic epsilon-greedy to advanced curiosity-driven methods. These techniques help address the fundamental exploration-exploitation dilemma in reinforcement learning by encouraging agents to visit unfamiliar states. The intrinsic motivation approaches (Curiosity Model and RND) are particularly useful for environments with sparse or delayed rewards where traditional exploration methods struggle.

---

# Page: Curiosity-Driven Exploration

# Curiosity-Driven Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/Curiosity_Model/Curiosity.py](contents/Curiosity_Model/Curiosity.py)
- [contents/Curiosity_Model/Random_Network_Distillation.py](contents/Curiosity_Model/Random_Network_Distillation.py)

</details>



## Purpose and Scope

This document explains the implementation of curiosity-driven exploration techniques in reinforcement learning, specifically focusing on the methods implemented in this repository. Curiosity-driven exploration addresses the exploration-exploitation dilemma by generating intrinsic rewards that encourage agents to explore unfamiliar states. This page covers two specific implementations: a dynamics-based curiosity model based on predicting state transitions, and Random Network Distillation (RND).

For information about other exploration techniques in reinforcement learning, see [Exploration Techniques](#3).

## Introduction to Curiosity-Driven Exploration

Traditional reinforcement learning algorithms often struggle with sparse reward environments where external feedback is rare. Curiosity-driven exploration addresses this by introducing intrinsic motivation mechanisms that reward the agent for exploring novel or surprising states.

The key insight is to have the agent develop a sense of "curiosity" about the environment, encouraging it to visit states where its understanding or prediction capabilities are poor.

```mermaid
graph TD
    subgraph "Traditional RL"
        A1["Agent"] --> B1["Environment"]
        B1 --> C1["Extrinsic Reward"]
        C1 --> A1
    end
    
    subgraph "Curiosity-Driven RL"
        A2["Agent"] --> B2["Environment"]
        B2 --> C2["Extrinsic Reward"]
        B2 --> D2["State"]
        D2 --> E2["Curiosity Module"]
        E2 --> F2["Intrinsic Reward"]
        C2 --> G2["Total Reward"]
        F2 --> G2
        G2 --> A2
    end
```

Sources: [contents/Curiosity_Model/Curiosity.py:1-3](). [contents/Curiosity_Model/Random_Network_Distillation.py:1-3]()

## Implemented Methods

This repository implements two methods for curiosity-driven exploration:

### 1. Dynamics-Based Curiosity Model

This implementation is based on the paper "Large-Scale Study of Curiosity-Driven Learning". It generates intrinsic rewards by measuring the error between predicted and actual next states.

```mermaid
graph TD
    S["State (s)"] --> SA["State-Action Pair"]
    A["Action (a)"] --> SA
    SA --> DYN["Dynamics Network"]
    DYN --> PS["Predicted Next State (dyn_s_)"]
    NS["Actual Next State (s')"] --> DIFF["squared_diff"]
    PS --> DIFF
    DIFF --> IR["Intrinsic Reward"]
    ER["Extrinsic Reward"] --> TR["Total Reward"]
    IR --> TR
    TR --> Q["Q-Learning Update"]
```

The dynamics network learns to predict the next state based on the current state and action. The prediction error serves as an intrinsic reward, motivating the agent to explore areas where its dynamics model is inaccurate.

Sources: [contents/Curiosity_Model/Curiosity.py:9-66](). [contents/Curiosity_Model/Curiosity.py:67-80]()

### 2. Random Network Distillation (RND)

This implementation is based on the paper "Exploration by Random Network Distillation". It uses two networks: a fixed random network that produces random encodings of states, and a predictor network that learns to match these encodings.

```mermaid
graph TD
    NS["Next State (s')"] --> RN["Fixed Random Network"]
    NS --> PN["Predictor Network"]
    RN --> RE["Random Encoding (rand_encode_s_)"]
    PN --> PE["Predicted Encoding (out)"]
    RE --> DIFF["Difference (ri)"]
    PE --> DIFF
    DIFF --> IR["Intrinsic Reward"]
    ER["Extrinsic Reward"] --> TR["Total Reward"]
    IR --> TR
    TR --> Q["Q-Learning Update"]
```

The intrinsic reward is the error between the random network's output and the predictor's output. Since the random network is fixed, the predictor can only reduce this error for states it has seen frequently, thus encouraging exploration of novel states.

Sources: [contents/Curiosity_Model/Random_Network_Distillation.py:9-69](). [contents/Curiosity_Model/Random_Network_Distillation.py:71-81]()

## Implementation Architecture

Both curiosity methods are implemented using the `CuriosityNet` class, which integrates the curiosity mechanism with a DQN-based reinforcement learning algorithm.

```mermaid
classDiagram
    class CuriosityNet {
        +n_a: int
        +n_s: int
        +lr: float
        +gamma: float
        +epsilon: float
        +replace_target_iter: int
        +memory_size: int
        +batch_size: int
        +memory: numpy.array
        +sess: tf.Session
        +_build_nets()
        +_build_dynamics_net()//_build_predictor()
        +_build_dqn()
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
    }
```

### Key Components

#### 1. Network Architecture for Dynamics-Based Curiosity

The `_build_dynamics_net` method creates a neural network that predicts the next state from the current state and action:

```mermaid
graph TD
    subgraph "Dynamics Network"
        SA["sa: State-Action"] --> DL["Dense Layer (32 units, ReLU)"]
        DL --> PS["dyn_s_: Predicted Next State"]
    end
    PS --> DIFF["squared_diff = MSE(encoded_s_ - dyn_s_)"]
    NS["encoded_s_: Actual Next State"] --> DIFF
```

Sources: [contents/Curiosity_Model/Curiosity.py:67-80]()

#### 2. Network Architecture for Random Network Distillation

The RND implementation uses two key components:

```mermaid
graph TD
    subgraph "Random Network"
        S1["s_: Next State"] --> RD["Dense Layer (s_encode_size)"]
        RD --> RE["rand_encode_s_: Random Encoding"]
    end
    
    subgraph "Predictor Network"
        S2["s_: Next State"] --> PD1["Dense Layer (128 units, ReLU)"]
        PD1 --> PD2["Dense Layer (s_encode_size)"]
        PD2 --> PE["out: Predicted Encoding"]
    end
    
    RE --> DIFF["ri = MSE(rand_encode_s_ - out)"]
    PE --> DIFF
```

Sources: [contents/Curiosity_Model/Random_Network_Distillation.py:60-81]()

#### 3. DQN Integration

Both implementations integrate the curiosity rewards with a standard DQN architecture:

```mermaid
graph TD
    subgraph "DQN Architecture"
        S["s: Current State"] --> EL["eval_net: Dense(128, ReLU)"]
        EL --> Q["q: Action Values"]
        
        S_ ["s_: Next State"] --> TL["target_net: Dense(128, ReLU)"]
        TL --> Q_["q_: Next Action Values"]
        
        Q_ --> QT["q_target = r + intrinsic_r + gamma * max(q_)"]
        R["Extrinsic Reward"] --> QT
        IR["Intrinsic Reward"] --> QT
        
        QT --> LOSS["TD Error"]
        QWA["q_wrt_a: Q-value for Chosen Action"] --> LOSS
    end
```

Sources: [contents/Curiosity_Model/Curiosity.py:82-100](). [contents/Curiosity_Model/Random_Network_Distillation.py:83-101]()

## Implementation Details

### Dynamics-Based Curiosity (`Curiosity.py`)

The dynamics-based curiosity approach uses these key components:

1. **Intrinsic Reward Calculation**: The squared difference between predicted and actual next states
   ```python
   squared_diff = tf.reduce_sum(tf.square(encoded_s_ - dyn_s_), axis=1)  # intrinsic reward
   ```

2. **Total Reward Calculation**: Combining intrinsic and extrinsic rewards
   ```python
   total_reward = tf.add(curiosity, tfr, name="total_r")
   ```

3. **Delayed Training**: The dynamics network is trained less frequently to maintain curiosity
   ```python
   if self.learn_step_counter % 1000 == 0:  # delay training in order to stay curious
       self.sess.run(self.dyn_train, feed_dict={self.tfs: bs, self.tfa: ba, self.tfs_: bs_})
   ```

Sources: [contents/Curiosity_Model/Curiosity.py:76-77](). [contents/Curiosity_Model/Curiosity.py:63-64](). [contents/Curiosity_Model/Curiosity.py:134-135]()

### Random Network Distillation (`Random_Network_Distillation.py`)

The RND approach has these distinctive features:

1. **Fixed Random Network**: A network with frozen weights that provides random encodings
   ```python
   with tf.variable_scope("random_net"):
       rand_encode_s_ = tf.layers.dense(tfs_, self.s_encode_size)
   ```

2. **Predictor Network**: A trainable network that tries to match the random network's output
   ```python
   with tf.variable_scope("predictor"):
       net = tf.layers.dense(s_, 128, tf.nn.relu)
       out = tf.layers.dense(net, self.s_encode_size)
   ```

3. **Intrinsic Reward**: The prediction error between the random and predictor networks
   ```python
   ri = tf.reduce_sum(tf.square(rand_encode_s_ - out), axis=1)  # intrinsic reward
   ```

4. **Delayed Predictor Training**: Similar to the dynamics-based approach
   ```python
   if self.learn_step_counter % 100 == 0:  # delay training in order to stay curious
       self.sess.run(self.pred_train, feed_dict={self.tfs_: bs_})
   ```

Sources: [contents/Curiosity_Model/Random_Network_Distillation.py:61-62](). [contents/Curiosity_Model/Random_Network_Distillation.py:72-74](). [contents/Curiosity_Model/Random_Network_Distillation.py:77](). [contents/Curiosity_Model/Random_Network_Distillation.py:135-136]()

## Usage Example

Both implementations demonstrate their effectiveness on the MountainCar-v0 environment, which has sparse rewards:

```python
env = gym.make('MountainCar-v0')
env = env.unwrapped

# Create curiosity-driven agent
dqn = CuriosityNet(n_a=3, n_s=2, lr=0.01, output_graph=False)

# Training loop
for epi in range(200):
    s = env.reset()
    steps = 0
    while True:
        a = dqn.choose_action(s)
        s_, r, done, info = env.step(a)
        dqn.store_transition(s, a, r, s_)
        dqn.learn()
        if done:
            print('Epi: ', epi, "| steps: ", steps)
            ep_steps.append(steps)
            break
        s = s_
        steps += 1
```

The training process records the number of steps per episode and plots them to show the learning progress.

Sources: [contents/Curiosity_Model/Curiosity.py:139-163](). [contents/Curiosity_Model/Random_Network_Distillation.py:140-164]()

## Benefits and Applications

Curiosity-driven exploration offers several advantages:

1. **Sparse Reward Environments**: Particularly effective in environments where extrinsic rewards are rare
2. **Improved Exploration**: Helps avoid getting stuck in local optima by encouraging exploration of novel states
3. **Sample Efficiency**: Can reduce the number of environment interactions needed to learn effective policies
4. **Internal Motivation**: Provides a learning signal even when the environment gives no feedback

The implementations demonstrate these benefits on the MountainCar-v0 environment, where standard exploration strategies (like ε-greedy) often require many more episodes to find a solution.

## Comparison of Methods

| Feature | Dynamics-Based Curiosity | Random Network Distillation |
|---------|--------------------------|----------------------------|
| Basic Principle | Prediction error of state transitions | Prediction error of random encodings |
| Network Components | Dynamics prediction network | Fixed random network + predictor network |
| Intrinsic Reward | Error between predicted and actual next state | Error between random and predicted encodings |
| Training Delay | Every 1000 steps | Every 100 steps |
| Implementation Complexity | Moderate | Moderate |
| Memory Requirements | Lower (no additional encoding size parameter) | Higher (uses `s_encode_size` parameter) |

Sources: [contents/Curiosity_Model/Curiosity.py:134-135](). [contents/Curiosity_Model/Random_Network_Distillation.py:135-136]()

## Integration with Other RL Algorithms

Both curiosity implementations are built on top of DQN but can be integrated with other reinforcement learning algorithms. The key integration point is the reward calculation, where the intrinsic reward can be added to the extrinsic reward before updating the value function or policy.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This page provides an overview of the different environments used for testing and training reinforcement learning algorithms in this repository. Environments are essential components of reinforcement learning systems as they provide the interface between agents and the world they're learning to navigate.

## Environment Types

The repository contains three main categories of environments:

1. **Maze Environments**: Grid-based environments used primarily with tabular methods like Q-Learning and SARSA
2. **OpenAI Gym Environments**: Standard benchmark environments used with deep reinforcement learning algorithms
3. **Custom Environments**: Specialized environments created for specific tasks or experiments

Each environment type follows the standard reinforcement learning interaction pattern: the agent takes an action, the environment returns a new state and reward, and this process repeats until learning is complete.

```mermaid
flowchart TD
    subgraph "Environment-Agent Interaction"
        Agent["Agent"] --> |"Action"| Environment["Environment"]
        Environment --> |"State, Reward, Done"| Agent
    end
```

Sources: README.md

## Maze Environments

Maze environments are grid-based worlds where agents must navigate from a starting position to a goal while avoiding obstacles. These environments are primarily used with the tabular methods implemented in the repository.

### Key Features

- **Grid Structure**: Environments are represented as 2D grids
- **Visual Rendering**: Provides graphical representation of the maze
- **Simple State Space**: States are represented as coordinates in the grid
- **Discrete Action Space**: Typically four actions (up, down, left, right)
- **Terminal States**: Clear goal states that end the episode

### Maze Environment Implementation

The maze environments are implemented in the repository in multiple locations, with similar structure but adapted for specific algorithms:

```mermaid
classDiagram
    class MazeEnv {
        +__init__(height, width, start_point, end_point)
        +reset()
        +step(action)
        +render()
        -build_maze()
        -get_state()
    }
    
    class QLearningMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    class SarsaMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    class SarsaLambdaMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    MazeEnv <|-- QLearningMaze
    MazeEnv <|-- SarsaMaze
    MazeEnv <|-- SarsaLambdaMaze
```

Sources: README.md

The core maze environment is used in multiple algorithm implementations:

- Q-Learning maze environment: used in the Q-Learning algorithm
- SARSA maze environment: used in the SARSA algorithm
- SARSA-λ maze environment: used in the SARSA with eligibility traces algorithm

These maze environments provide a simple but effective testbed for demonstrating the core concepts of reinforcement learning.

## OpenAI Gym Environments

The repository integrates with [OpenAI Gym](https://gym.openai.com/), a widely-used toolkit for developing and comparing reinforcement learning algorithms. Gym provides a standardized API for environments and a collection of benchmark problems.

### Supported Gym Environments

The repository primarily uses the following Gym environments:

| Environment | Description | Action Space | State Space | Used with Algorithms |
|-------------|-------------|-------------|-------------|----------------------|
| CartPole-v0 | Balance a pole on a cart | Discrete (2) | Continuous (4) | DQN, A3C |
| Pendulum-v0 | Swing up and balance an inverted pendulum | Continuous (1) | Continuous (3) | DDPG, Policy Gradient, A3C |
| BipedalWalker-v2 | Make a 2D biped walker walk | Continuous (4) | Continuous (24) | DDPG, PPO |

### Environment Integration

The repository connects to Gym environments through a consistent interface, allowing the reinforcement learning algorithms to interact with them in a standardized way:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "Gym Environment"
    
    Agent->>Env: env = gym.make("Environment-v0")
    Agent->>Env: state = env.reset()
    loop Episode
        Agent->>Agent: action = select_action(state)
        Agent->>Env: state_next, reward, done, info = env.step(action)
        Agent->>Agent: learn(state, action, reward, state_next, done)
        Agent->>Agent: state = state_next
        alt done == True
            Agent->>Env: state = env.reset()
        end
    end
```

Sources: README.md

## Custom Environments

The repository also includes several custom environments created for specific experiments or to demonstrate particular reinforcement learning concepts.

### 2D Car Environment

A 2D car simulation environment where the agent must learn to drive a car to a target position while avoiding obstacles.

```mermaid
classDiagram
    class Car2D {
        +reset()
        +step(action)
        +render()
        -car_dynamics
        -collision_detection
        -compute_reward()
    }
```

Sources: README.md

### Robot Arm Environment

A robot arm simulation where the agent must learn to control a multi-joint arm to reach target positions.

```mermaid
classDiagram
    class RobotArm {
        +reset()
        +step(action)
        +render()
        -forward_kinematics()
        -compute_reward()
    }
```

Sources: README.md

## Environment-Algorithm Compatibility

Different reinforcement learning algorithms are designed to work with specific types of environments, particularly with respect to discrete vs. continuous action and state spaces. The following table shows the compatibility between algorithms and environment types:

| Algorithm | Discrete Action Spaces | Continuous Action Spaces | Used Environments |
|-----------|------------------------|--------------------------|-------------------|
| Q-Learning | ✓ | ✗ | Maze |
| SARSA | ✓ | ✗ | Maze |
| SARSA-λ | ✓ | ✗ | Maze |
| DQN Family | ✓ | ✗ | CartPole |
| Policy Gradient | ✓ | ✓ | CartPole, Pendulum |
| DDPG | ✗ | ✓ | Pendulum, Robot Arm, 2D Car |
| A3C | ✓ | ✓ | CartPole, Pendulum |
| PPO | ✓ | ✓ | Pendulum, BipedalWalker |

The environment-algorithm relationship can be visualized as follows:

```mermaid
graph TD
    subgraph "Environments"
        Maze["Maze"]
        CartPole["CartPole"]
        Pendulum["Pendulum"]
        BipWalk["BipedalWalker"]
        RobArm["Robot Arm"]
        Car2D["2D Car"]
    end

    subgraph "Algorithms"
        subgraph "Value-Based Methods"
            QL["Q-Learning"]
            SARSA["SARSA"]
            SARSALam["SARSA-λ"]
            DQN["DQN Family"]
        end
        
        subgraph "Policy-Based Methods"
            PG["Policy Gradient"]
            PPO["PPO"]
        end
        
        subgraph "Actor-Critic Methods"
            AC["Actor-Critic"]
            A3C["A3C"]
            DDPG["DDPG"]
        end
    end

    QL --- Maze
    SARSA --- Maze
    SARSALam --- Maze
    
    DQN --- CartPole
    
    PG --- CartPole
    PG --- Pendulum
    
    AC --- Pendulum
    
    A3C --- CartPole
    A3C --- Pendulum
    
    DDPG --- Pendulum
    DDPG --- RobArm
    DDPG --- Car2D
    DDPG --- BipWalk
    
    PPO --- Pendulum
    PPO --- BipWalk
```

Sources: README.md

## Common Environment Interface

All environments in the repository follow a similar interface pattern, which aligns with the standard gym interface:

```mermaid
classDiagram
    class Environment {
        +reset(): state
        +step(action): state, reward, done, info
        +render()
        +close()
    }
```

### Core Methods

1. `reset()`: Resets the environment to an initial state and returns the initial observation.
2. `step(action)`: Takes an action in the current environment state, and returns:
   - `state`: The new state after taking the action
   - `reward`: The reward received for the action
   - `done`: Boolean flag indicating if the episode has terminated
   - `info`: Additional information (optional)
3. `render()`: Visualizes the current state of the environment
4. `close()`: Cleans up resources when the environment is no longer needed

This consistent interface allows algorithm implementations to work with different environments through a standardized API, making the code more modular and extensible.

Sources: README.md

## Conclusion

Environments are a critical component of the reinforcement learning framework in this repository. They provide the interface that agents interact with to learn optimal behaviors. The repository supports a range of environments from simple maze environments to complex custom simulations, allowing for experimentation with different reinforcement learning algorithms across various problem domains.

For more details on specific reinforcement learning algorithms and how they interact with these environments, see:
- [Basic Value-Based Methods](#2.1)
- [Deep Q-Network (DQN) Family](#2.2)
- [Policy-Based and Actor-Critic Methods](#2.3)

---

# Page: Maze Environments

# Maze Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/2_Q_Learning_maze/maze_env.py](contents/2_Q_Learning_maze/maze_env.py)
- [contents/3_Sarsa_maze/maze_env.py](contents/3_Sarsa_maze/maze_env.py)
- [contents/4_Sarsa_lambda_maze/maze_env.py](contents/4_Sarsa_lambda_maze/maze_env.py)

</details>



## Purpose and Overview

This page documents the maze environments used throughout the Reinforcement Learning with TensorFlow repository. These environments serve as simple testbeds for fundamental reinforcement learning algorithms, particularly the tabular methods like Q-Learning, SARSA, and SARSA(λ).

The maze environments provide a discrete state and action space with clear visual feedback, making them ideal for understanding and visualizing how agents learn to navigate from a starting position to a goal while avoiding obstacles.

Sources: [contents/2_Q_Learning_maze/maze_env.py:1-12](), [contents/3_Sarsa_maze/maze_env.py:1-13](), [contents/4_Sarsa_lambda_maze/maze_env.py:1-13]()

## Environment Structure

The maze is implemented as a grid world with the following components:

- **Red rectangle**: The agent/explorer that learns to navigate the environment
- **Black rectangles**: Obstacles ("hells") that provide negative rewards (-1)
- **Yellow circle**: The goal ("paradise") that provides positive reward (+1)
- **White grid cells**: Empty spaces ("ground") with neutral reward (0)

The environment is rendered using Tkinter and follows a standard reinforcement learning interface with `reset()`, `step(action)`, and `render()` methods.

### Maze Environment Diagram

```mermaid
graph TD
    subgraph "Maze Environment Components"
        A["Agent"] --- RS["Red Square"]
        O["Obstacles"] --- BR["Black Rectangles"]
        G["Goal"] --- YC["Yellow Circle"]
        E["Empty Space"] --- WC["White Cells"]
    end

    subgraph "State Representation"
        RS --- Coords["Canvas Coordinates"]
        Coords --- Position["(x1, y1, x2, y2)"]
    end

    subgraph "Action Space"
        Act["Actions"] --- Up["'u' (0): Up"]
        Act --- Down["'d' (1): Down"]
        Act --- Left["'l' (2): Left"]
        Act --- Right["'r' (3): Right"]
    end

    subgraph "Reward Structure"
        R["Rewards"] --- HellR["-1: Hit Obstacle"] 
        R --- GoalR["+1: Reach Goal"]
        R --- NeutralR["0: Empty Space"]
    end
```

Sources: [contents/3_Sarsa_maze/maze_env.py:1-13](), [contents/3_Sarsa_maze/maze_env.py:25-34]()

## Implementation Details

The maze environment is implemented as a Python class that inherits from `tk.Tk` for window management and rendering capabilities.

### Main Components

```mermaid
classDiagram
    class Maze {
        +action_space: list['u', 'd', 'l', 'r']
        +n_actions: int = 4
        +canvas: tkCanvas
        +_build_maze()
        +reset() List[float]
        +step(action) Tuple[List[float], float, bool]
        +render()
    }
```

Sources: [contents/2_Q_Learning_maze/maze_env.py:29-133](), [contents/3_Sarsa_maze/maze_env.py:30-133](), [contents/4_Sarsa_lambda_maze/maze_env.py:30-133]()

### Key Constants and Parameters

The maze dimensions and visual properties are controlled by the following constants:

| Constant | Value | Description |
|----------|-------|-------------|
| `UNIT`   | 40    | Size of each grid cell in pixels |
| `MAZE_H` | 4     | Height of the maze in grid cells |
| `MAZE_W` | 4     | Width of the maze in grid cells  |

Sources: [contents/2_Q_Learning_maze/maze_env.py:24-26](), [contents/3_Sarsa_maze/maze_env.py:25-27](), [contents/4_Sarsa_lambda_maze/maze_env.py:25-27]()

## Environment Interface

The maze environment follows a standard RL interface with three main methods:

### 1. Initialization and Building

When a `Maze` object is instantiated, it initializes the Tkinter window and calls `_build_maze()` to set up the grid, obstacles, goal, and agent's initial position.

```python
def __init__(self):
    # Initialize Tkinter window
    # Define action space
    # Set up maze canvas and elements
```

The `_build_maze()` method creates:
- A grid structure with lines
- Two "hell" obstacles (black rectangles)
- A goal (yellow circle)
- The agent (red rectangle)

Sources: [contents/2_Q_Learning_maze/maze_env.py:29-82](), [contents/3_Sarsa_maze/maze_env.py:30-82]()

### 2. State Management

The environment's state is represented by the canvas coordinates of the agent (red rectangle). These coordinates are returned in the format `[x1, y1, x2, y2]` where:
- `(x1, y1)` is the top-left corner of the rectangle
- `(x2, y2)` is the bottom-right corner of the rectangle

#### Reset Method

```python
def reset(self):
    # Delete current agent
    # Create new agent at starting position
    # Return initial state (coordinates)
```

Sources: [contents/2_Q_Learning_maze/maze_env.py:83-93](), [contents/3_Sarsa_maze/maze_env.py:84-94]()

#### Step Method

```python
def step(self, action):
    # Get current state
    # Determine movement based on action
    # Move agent
    # Get new state
    # Calculate reward and check if episode is done
    # Return (next_state, reward, done)
```

The step method handles:
1. Action interpretation (0=up, 1=down, 2=right, 3=left)
2. Boundary checking to prevent the agent from moving off the grid
3. Movement of the agent
4. Reward calculation based on the new position
5. Determining if the episode is complete (reached goal or hit obstacle)

Sources: [contents/2_Q_Learning_maze/maze_env.py:95-128](), [contents/3_Sarsa_maze/maze_env.py:96-129]()

### 3. Visualization

The `render()` method updates the Tkinter window to show the current state:

```python
def render(self):
    time.sleep(0.1)  # Slow down rendering for visibility
    self.update()    # Update Tkinter window
```

Sources: [contents/2_Q_Learning_maze/maze_env.py:130-132](), [contents/3_Sarsa_maze/maze_env.py:131-133]()

## Integration with RL Algorithms

### Agent-Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Maze as "Maze Environment"
    
    Agent->>Maze: reset()
    Maze-->>Agent: initial_state
    
    loop Until episode ends
        Agent->>Agent: select_action(state)
        Agent->>Maze: step(action)
        Maze-->>Agent: next_state, reward, done
        Agent->>Agent: learn(state, action, reward, next_state)
        Agent->>Maze: render()
        
        alt done == True
            Agent->>Maze: reset()
            Maze-->>Agent: initial_state
        else done == False
            Agent->>Agent: state = next_state
        end
    end
```

Sources: [contents/2_Q_Learning_maze/maze_env.py:135-143]()

## Reward Structure

The maze environment has a simple reward structure:

| Event | Reward Value | Terminal State? |
|-------|--------------|----------------|
| Reaching the goal (yellow circle) | +1 | Yes |
| Hitting an obstacle (black rectangle) | -1 | Yes |
| Moving to an empty cell | 0 | No |

This reward structure encourages the agent to find the shortest path to the goal while avoiding obstacles.

Sources: [contents/2_Q_Learning_maze/maze_env.py:116-126](), [contents/3_Sarsa_maze/maze_env.py:117-127](), [contents/4_Sarsa_lambda_maze/maze_env.py:117-127]()

## Default Maze Layout

The default maze is a 4×4 grid with:
- Agent starting at position (0,0) (top-left corner)
- Goal at position (2,2) 
- Obstacles at positions (2,1) and (1,2)

```mermaid
graph TD
    subgraph "Default Maze Layout (4x4 Grid)"
        S["Start (0,0)"] --- A
        G["Goal (2,2)"] --- B
        H1["Hell (2,1)"] --- C
        H2["Hell (1,2)"] --- D
        
        A((0,0))
        B((2,2))
        C((2,1))
        D((1,2))
        
        style A fill:white,stroke:black
        style B fill:white,stroke:black
        style C fill:white,stroke:black
        style D fill:white,stroke:black
    end
```

The starting positions are defined during the `_build_maze()` method and reset positions in the `reset()` method.

Sources: [contents/2_Q_Learning_maze/maze_env.py:38-82](), [contents/2_Q_Learning_maze/maze_env.py:83-93]()

## Usage in the Codebase

The maze environment is used across multiple algorithms in the repository:

1. Q-Learning implementation: `contents/2_Q_Learning_maze/`
2. SARSA implementation: `contents/3_Sarsa_maze/`
3. SARSA(λ) implementation: `contents/4_Sarsa_lambda_maze/`

Each algorithm interacts with the maze environment through the standard interface described above. For details on the specific RL algorithms that use this environment, see:

- [Q-Learning](#2.1.1)
- [SARSA](#2.1.2)
- [SARSA(λ)](#2.1.3)

Sources: [contents/2_Q_Learning_maze/maze_env.py](), [contents/3_Sarsa_maze/maze_env.py](), [contents/4_Sarsa_lambda_maze/maze_env.py]()

## Customization

The maze environment can be customized by modifying:

1. Grid dimensions (`MAZE_H` and `MAZE_W` constants)
2. Cell size (`UNIT` constant)
3. Obstacle positions in the `_build_maze()` method
4. Starting position in the `reset()` method
5. Reward values in the `step()` method

This flexibility allows for creating more complex mazes to test the performance of different reinforcement learning algorithms.

Sources: [contents/2_Q_Learning_maze/maze_env.py:24-26](), [contents/2_Q_Learning_maze/maze_env.py:38-82]()

---

# Page: OpenAI Gym Environments

# OpenAI Gym Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/6_OpenAI_gym/RL_brain.py](contents/6_OpenAI_gym/RL_brain.py)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This page describes OpenAI Gym environments and how they are used within the reinforcement learning algorithms in this repository. For information about custom environments like the maze environment, see [Maze Environments](#4.1).

## What is OpenAI Gym?

OpenAI Gym is a toolkit for developing and comparing reinforcement learning algorithms. It provides a standard interface for environments, allowing algorithms to be tested across different problems without changing the core learning code. Gym offers a collection of environments ranging from classic control problems to Atari games.

Key features of OpenAI Gym:

- Standardized environment interface
- Various pre-implemented environments with different complexity levels
- Support for discrete and continuous action/state spaces
- Easy environment rendering for visualization
- Built-in reward mechanisms for reinforcement learning

Sources: `README.md`

## Environment Interface

The Gym environment interface follows a consistent pattern, making it easy to switch between different environments while using the same learning algorithm.

```mermaid
flowchart TD
    subgraph "Agent-Environment Interaction"
        Agent["Agent (DQN)"]
        Env["Gym Environment"]
        Agent -->|"action"| Env
        Env -->|"state, reward, done, info"| Agent
    end
```

The core interaction loop:

1. The environment provides an initial state
2. The agent selects an action based on the current state
3. The environment returns a new state, reward, done flag, and additional info
4. This process repeats until the episode ends (done = True)

The standard Gym environment methods include:

| Method | Description |
|--------|-------------|
| `env.reset()` | Reset the environment to an initial state and return the initial observation |
| `env.step(action)` | Take an action and return (next_state, reward, done, info) |
| `env.render()` | Render a visual representation of the current environment state |
| `env.close()` | Close the environment and free resources |

Sources: `contents/6_OpenAI_gym/RL_brain.py`

## DQN with OpenAI Gym

The repository implements a Deep Q-Network (DQN) that works with Gym environments. The DQN agent learns to maximize rewards by approximating the Q-value function using neural networks.

```mermaid
flowchart TD
    subgraph "DQN Components"
        EvalNet["Evaluation Network\n(Current Q-values)"]
        TargetNet["Target Network\n(Stable Q-values)"]
        Memory["Experience Replay\nMemory"]
        Action["Action Selection\n(ε-greedy)"]
    end

    subgraph "Learning Process"
        Store["Store Transition\n(s, a, r, s_)"]
        Sample["Sample Batch"]
        ComputeQ["Compute Q-target"]
        Update["Update Eval Network"]
        ReplaceTarget["Periodically Replace\nTarget Network"]
    end

    GymEnv["Gym Environment"] --> |"state"| Action
    Action --> |"action"| GymEnv
    GymEnv --> |"state, reward, next_state"| Store
    Store --> Memory
    Memory --> Sample
    Sample --> ComputeQ
    EvalNet --> Action
    TargetNet --> ComputeQ
    ComputeQ --> Update
    Update --> EvalNet
    EvalNet --> ReplaceTarget
    ReplaceTarget --> TargetNet
```

The DQN agent is implemented in the `DeepQNetwork` class, which handles:

1. Neural network architecture for Q-value approximation
2. Experience replay for efficient learning
3. Target network for stability
4. Exploration-exploitation balance

Sources: `contents/6_OpenAI_gym/RL_brain.py`

## Key Gym Environments Used

The repository demonstrates reinforcement learning algorithms on several Gym environments:

```mermaid
flowchart LR
    subgraph "Discrete Action Environments"
        CartPole["CartPole-v0\n(Balance pole)"]
        MountainCar["MountainCar-v0\n(Reach flag)"]
    end

    subgraph "Continuous Action Environments"
        Pendulum["Pendulum-v0\n(Swing up)"]
        BipedalWalker["BipedalWalker-v2\n(Walking robot)"]
    end

    subgraph "Algorithms"
        DQN["Deep Q-Network"]
        DoubleDQN["Double DQN"]
        DuelingDQN["Dueling DQN"]
        PER["Prioritized Experience\nReplay DQN"]
        PG["Policy Gradient"]
        AC["Actor-Critic"]
        DDPG["Deep Deterministic\nPolicy Gradient"]
        A3C["Asynchronous Advantage\nActor-Critic"]
        PPO["Proximal Policy\nOptimization"]
    end

    CartPole --- DQN
    CartPole --- DoubleDQN
    CartPole --- DuelingDQN
    CartPole --- PER
    CartPole --- PG
    CartPole --- AC
    CartPole --- A3C
    
    MountainCar --- DQN
    
    Pendulum --- PG
    Pendulum --- AC
    Pendulum --- DDPG
    Pendulum --- A3C
    
    BipedalWalker --- DDPG
    BipedalWalker --- PPO
```

### Common Environment Characteristics

| Environment | State Space | Action Space | Reward System | Typical Episode Length |
|-------------|-------------|--------------|---------------|------------------------|
| CartPole-v0 | 4D Continuous | 2D Discrete | +1 per step | 200 steps |
| MountainCar-v0 | 2D Continuous | 3D Discrete | -1 per step | 200 steps |
| Pendulum-v0 | 3D Continuous | 1D Continuous | Negative cost based on angle and velocity | 200 steps |
| BipedalWalker-v2 | 24D Continuous | 4D Continuous | +1 for moving forward, penalties for torque/falls | 1600 steps |

Sources: `README.md`

## Deep Q-Network Implementation Details

The DQN implementation in the repository is designed to work with Gym environments and consists of these main components:

### Network Architecture

The DQN uses two identical neural networks:
- Evaluation Network: Updates frequently, used for action selection
- Target Network: Updates periodically, used for stable learning targets

Each network has:
- Input layer matching the environment's state dimension
- Hidden layer with 10 neurons and ReLU activation
- Output layer with size matching the action space

```mermaid
flowchart LR
    subgraph "Neural Network Architecture"
        Input["Input Layer\n(state)"]
        Hidden["Hidden Layer\n(10 neurons, ReLU)"]
        Output["Output Layer\n(Q-values for each action)"]
        
        Input --> Hidden
        Hidden --> Output
    end
```

Sources: `contents/6_OpenAI_gym/RL_brain.py:66-110`

### Core DQN Methods

The `DeepQNetwork` class implements these key methods:

- `store_transition(s, a, r, s_)`: Stores experience in replay memory
- `choose_action(observation)`: Selects actions using ε-greedy policy
- `learn()`: Updates networks based on sampled experiences

Sources: `contents/6_OpenAI_gym/RL_brain.py:111-198`

### Experience Replay

The DQN uses a fixed-size memory buffer to store transitions (state, action, reward, next_state). During learning, random batches are sampled from this memory to break correlations between consecutive experiences.

```mermaid
flowchart TD
    subgraph "Experience Replay Process"
        Observe["Observe Transition\n(s, a, r, s')"]
        Store["Store in Memory Buffer"]
        Sample["Sample Random Batch"]
        Learn["Update Network\nBased on Batch"]
        
        Observe --> Store
        Store --> Sample
        Sample --> Learn
        Learn --> Observe
    end
```

Sources: `contents/6_OpenAI_gym/RL_brain.py:111-121`, `contents/6_OpenAI_gym/RL_brain.py:141-146`

### Q-Learning Update

The Q-learning update follows these steps:
1. Sample a batch of transitions from memory
2. Compute Q-values for current states using evaluation network
3. Compute Q-values for next states using target network
4. Create target Q-values by combining rewards with discounted future Q-values
5. Update the evaluation network to reduce the difference between current and target Q-values

Sources: `contents/6_OpenAI_gym/RL_brain.py:147-194`

## Example Usage with OpenAI Gym

To use a Gym environment with the DQN implementation in this repository, the general pattern is:

1. Import the required modules
2. Create the Gym environment
3. Initialize the DQN agent with appropriate parameters
4. Run the training loop:
   - Get observations from the environment
   - Choose actions using the agent
   - Execute actions in the environment
   - Store transitions
   - Periodically update the agent

A typical training loop would look like:

```python
import gym
from RL_brain import DeepQNetwork

# Create environment
env = gym.make('CartPole-v0')
n_actions = env.action_space.n
n_features = env.observation_space.shape[0]

# Initialize DQN agent
RL = DeepQNetwork(n_actions, n_features,
                  learning_rate=0.01,
                  reward_decay=0.9,
                  e_greedy=0.9,
                  replace_target_iter=100,
                  memory_size=2000)

# Training loop
for episode in range(300):
    observation = env.reset()
    
    while True:
        # Render environment (optional)
        env.render()
        
        # Choose action based on observation
        action = RL.choose_action(observation)
        
        # Take action and get next observation and reward
        observation_, reward, done, info = env.step(action)
        
        # Store transition for learning
        RL.store_transition(observation, action, reward, observation_)
        
        # Replace observation
        observation = observation_
        
        # Learn when enough experiences are collected
        if (step > 200) and (step % 5 == 0):
            RL.learn()
            
        if done:
            break
            
    print('Episode finished')

# Plot cost history
RL.plot_cost()
```

Sources: `contents/6_OpenAI_gym/RL_brain.py`

## Integration with Other Algorithms

The repository extends the basic DQN algorithm to include several variants that work with Gym environments:

| Algorithm | Key Improvements | Suitable Environments |
|-----------|------------------|------------------------|
| Double DQN | Reduces overestimation of Q-values | CartPole, MountainCar |
| Dueling DQN | Separate value and advantage streams | CartPole, Atari games |
| Prioritized Experience DQN | Prioritizes important transitions | CartPole, Atari games |
| Policy Gradient | Direct policy optimization | CartPole, Pendulum |
| Actor-Critic | Combined policy and value functions | CartPole, Pendulum |
| DDPG | Continuous action spaces | Pendulum, BipedalWalker |
| A3C | Parallel training with multiple agents | CartPole, Pendulum |
| PPO | Stable policy updates | BipedalWalker |

Sources: `README.md`

## Conclusion

OpenAI Gym provides a standardized interface for reinforcement learning environments, allowing easy implementation and comparison of algorithms. The repository demonstrates how to use various reinforcement learning algorithms with Gym environments, particularly focusing on the Deep Q-Network implementation.

For more advanced environment usage, see the specific algorithm implementations throughout the repository.

---

# Page: Advanced Custom Environments

# Advanced Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/2D_car/DDPG.py](experiments/2D_car/DDPG.py)
- [experiments/Robot_arm/DDPG.py](experiments/Robot_arm/DDPG.py)
- [experiments/Solve_BipedalWalker/A3C.py](experiments/Solve_BipedalWalker/A3C.py)
- [experiments/Solve_BipedalWalker/A3C_rnn.py](experiments/Solve_BipedalWalker/A3C_rnn.py)
- [experiments/Solve_BipedalWalker/DDPG.py](experiments/Solve_BipedalWalker/DDPG.py)

</details>



## Purpose and Scope

This document provides technical details about the advanced custom environments implemented in the codebase. These environments are designed for testing and demonstrating more complex reinforcement learning algorithms, particularly those handling continuous action spaces and challenging control tasks. For information about basic maze environments, see [Maze Environments](#4.1), and for standard OpenAI Gym environments, see [OpenAI Gym Environments](#4.2).

The custom environments covered in this document include:
- Robot Arm environment
- 2D Car environment 
- Integration with complex OpenAI Gym environments (BipedalWalker)

## Environment Architecture

Custom environments in this codebase follow a consistent architecture pattern that enables seamless integration with various reinforcement learning algorithms.

```mermaid
classDiagram
    class "BaseEnvironment" {
        +state_dim
        +action_dim
        +action_bound
        +reset()
        +step(action)
        +render()
    }
    
    class "ArmEnv" {
        +state_dim
        +action_dim
        +action_bound
        +reset()
        +step(action)
        +render()
        -get_distance_reward()
    }
    
    class "CarEnv" {
        +state_dim
        +action_dim
        +action_bound
        +reset()
        +step(action)
        +render()
        +set_fps()
        -get_sensor_info()
    }
    
    class "OpenAI Gym" {
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
    }
    
    "BaseEnvironment" <|-- "ArmEnv"
    "BaseEnvironment" <|-- "CarEnv"
```

Sources: [experiments/Robot_arm/DDPG.py:24-45](), [experiments/2D_car/DDPG.py:24-47]()

### Environment Interface

All custom environments implement a consistent interface to ensure compatibility with different algorithms:

| Method/Property | Purpose |
|-----------------|---------|
| `state_dim`     | Dimension of the state/observation space |
| `action_dim`    | Dimension of the action space |
| `action_bound`  | Upper and lower bounds for continuous actions |
| `reset()`       | Reset environment to initial state, return initial observation |
| `step(action)`  | Execute action, return next state, reward, done flag |
| `render()`      | Visualize the current environment state |

This interface ensures that environments can be easily swapped without changing the learning algorithm implementation.

Sources: [experiments/Robot_arm/DDPG.py:24-47](), [experiments/2D_car/DDPG.py:24-47]()

## Robot Arm Environment

The Robot Arm environment implements a robotic arm that attempts to reach a target point in 2D space.

```mermaid
flowchart TD
    subgraph "Robot Arm Environment"
        A["Initial State"] --> B["Agent Action\n(Joint Movement)"]
        B --> C["Environment Update\n(Arm Position)"]
        C --> D["Distance Calculation"]
        D --> E["Reward Computation"]
        E --> F["New State"]
        F --> B
    end
    
    subgraph "Reward System"
        R1["Distance Reward\n(Inverse Distance)"]
        R2["Touch Reward\n(+1)"]
        R3["Stay Reward\n(+10 if staying at target)"]
        R1 --- R2 --- R3
    end
```

Sources: [experiments/Robot_arm/DDPG.py:1-9]()

### State and Action Spaces

- **State Space**: Geographic position information about the arm relative to the target point
- **Action Space**: Continuous joint angle movements for the arm
- **Reward System**:
  - Negative reward proportional to distance from the target
  - +1 reward when touching the target
  - +10 reward when staying at the target for a specified duration

The environment is designed to work with continuous control algorithms like DDPG, providing complex kinematics that challenge the learning process.

```mermaid
graph TD
    subgraph "Robot Arm Training Loop"
        Start["Initialize Arm Environment\nArmEnv(mode)"] --> Reset["s = env.reset()"]
        Reset --> Action["a = actor.choose_action(s)\nAdd exploration noise"]
        Action --> Step["s_, r, done = env.step(a)"]
        Step --> Store["Store transition in memory"]
        Store --> Learn["critic.learn()\nactor.learn()"]
        Learn --> Update["s = s_"]
        Update --> Check["Done or Max Steps?"]
        Check -->|"No"| Action
        Check -->|"Yes"| Reset
    end
```

Sources: [experiments/Robot_arm/DDPG.py:215-255]()

### Implementation Details

The Robot Arm environment is used with the DDPG (Deep Deterministic Policy Gradient) algorithm, which is well-suited for continuous control tasks. The implementation includes:

- Two training modes: 'easy' and 'hard', controlling the difficulty of arm control
- Replay memory for storing transitions and enabling off-policy learning
- Exploration noise that gradually decays as training progresses
- Actor and critic networks for policy and value estimation

The DDPG implementation for the Robot Arm combines:
- An actor network that maps states directly to deterministic actions
- A critic network that estimates the Q-value of state-action pairs
- Target networks to stabilize learning

Sources: [experiments/Robot_arm/DDPG.py:59-104](), [experiments/Robot_arm/DDPG.py:112-168]()

## 2D Car Environment

The 2D Car environment simulates a car with sensor inputs navigating a 2D space with obstacles.

```mermaid
flowchart LR
    subgraph "2D Car Environment Components"
        Car["Car Agent"] --> Sensors["5 Distance Sensors"]
        Sensors --> State["State Vector"]
        Car --> Actions["Continuous Control\n(Steering, Acceleration)"]
        Actions --> Physics["Physics Update"]
        Physics --> Collision["Collision Detection"]
        Collision --> Reward["Reward Signal\n(-1 for collision, 0 otherwise)"]
        Reward --> State
    end
```

Sources: [experiments/2D_car/DDPG.py:1-9]()

### State and Action Representation

- **State Space**: 5-dimensional vector containing distance readings from sensors
- **Action Space**: 
  - Continuous: Steering angle and acceleration/braking
  - Discrete (optional): Predefined movement commands
- **Reward System**:
  - Default reward of 0 for normal navigation
  - -1 penalty when collision occurs

The environment can operate in both continuous and discrete action modes, allowing for testing of different algorithm types.

```mermaid
graph TD
    subgraph "Car Environment Interaction Flow"
        Init["Initialize Car Environment\nCarEnv(discrete_action)"] --> Reset["s = env.reset()"]
        Reset --> Loop["Training Loop"]
        Loop --> Action["a = actor.choose_action(s)\nAdd exploration noise"]
        Action --> Step["s_, r, done = env.step(a)"]
        Step --> Check["Collision? (done=True)"]
        Check -->|"Yes"| Reset
        Check -->|"No"| Memory["Store transition\nUpdate state"]
        Memory --> Action
    end
```

Sources: [experiments/2D_car/DDPG.py:206-243]()

### Implementation Features

The 2D Car environment includes several notable features:

- Adjustable frame rate for visualization during evaluation
- Support for both continuous and discrete action spaces
- Realistic physics simulation for car movement
- Sensor system that provides distance information to obstacles
- Compatibility with DDPG and other continuous control algorithms

Sources: [experiments/2D_car/DDPG.py:252-263]()

## Integration with OpenAI Gym: BipedalWalker

While not a custom-built environment, the BipedalWalker environment from OpenAI Gym is extensively used in the codebase for testing advanced algorithms. It provides a challenging continuous control problem.

```mermaid
graph TD
    subgraph "BipedalWalker Environment Integration"
        Gym["OpenAI Gym\nBipedalWalker-v2"] --> Obs["Observation Space\n24-dimensional vector"]
        Gym --> Act["Action Space\n4-dimensional continuous vector"]
        Gym --> Rew["Reward System\n(-100 to 300+)"]
        
        Obs --> A3C["A3C Implementation"]
        Act --> A3C
        Rew --> A3C
        
        Obs --> DDPG["DDPG Implementation"]
        Act --> DDPG
        Rew --> DDPG
        
        Obs --> A3C_RNN["A3C with RNN Implementation"]
        Act --> A3C_RNN
        Rew --> A3C_RNN
    end
```

Sources: [experiments/Solve_BipedalWalker/A3C.py:1-43](), [experiments/Solve_BipedalWalker/A3C_rnn.py:1-43](), [experiments/Solve_BipedalWalker/DDPG.py:10-37]()

### State and Action Representation

The BipedalWalker environment has:

- **State Space**: 24-dimensional vector containing:
  - Hull angle, angular velocity, horizontal/vertical speed
  - Position of joints and joint angular speeds
  - Legs contact with ground
  - 10 lidar rangefinder measurements

- **Action Space**: 4-dimensional continuous vector controlling the torque applied to the walker's joints

- **Reward System**:
  - Positive rewards for moving forward
  - Up to 300+ points for reaching the far end
  - -100 penalty if the robot falls

The environment is particularly suited for testing advanced policy gradient methods.

```mermaid
graph TB
    subgraph "BipedalWalker Algorithm Integration"
        Env["gym.make('BipedalWalker-v2')"] --> A3C["A3C Algorithm"]
        Env --> A3C_RNN["A3C with RNN"]
        Env --> DDPG["DDPG Algorithm"]
        
        A3C --> GradientUpdate["Policy and Value Updates"]
        A3C_RNN --> RNN["Recurrent State Processing"]
        DDPG --> PER["Prioritized Experience Replay"]
        
        GradientUpdate --> Workers["Multiple Worker Agents"]
        RNN --> TimeSequence["Temporal State Processing"]
        PER --> Memory["Prioritized Memory Sampling"]
    end
```

Sources: [experiments/Solve_BipedalWalker/A3C.py:119-183](), [experiments/Solve_BipedalWalker/A3C_rnn.py:132-206]()

### Implementation Approaches

The codebase demonstrates three different approaches to solving the BipedalWalker environment:

1. **Standard A3C**:
   - Multiple parallel workers collecting experience
   - Asynchronous policy and value function updates
   - Direct state processing without sequence modeling

2. **A3C with RNN**:
   - Adds recurrent neural network for temporal state processing
   - Maintains hidden state throughout episodes
   - Better handles temporal dependencies in the environment

3. **DDPG with Prioritized Experience Replay**:
   - Off-policy learning with replay buffer
   - Prioritized sampling based on TD error
   - Continuous deterministic policy with exploration noise

Each implementation showcases different techniques for handling complex continuous control problems.

Sources: [experiments/Solve_BipedalWalker/A3C.py:44-118](), [experiments/Solve_BipedalWalker/A3C_rnn.py:44-117](), [experiments/Solve_BipedalWalker/DDPG.py:49-116]()

## Creating Custom Environments

To create new custom environments compatible with the codebase, the following interface should be implemented:

```mermaid
classDiagram
    class "Custom Environment" {
        +state_dim: int
        +action_dim: int
        +action_bound: List[float]
        +reset() State
        +step(action) State, Reward, Done
        +render() void
    }
    
    class "RL Algorithm" {
        +choose_action(state) Action
        +learn(state, action, reward, next_state) void
    }
    
    "Custom Environment" --> "RL Algorithm": Provides states and rewards
    "RL Algorithm" --> "Custom Environment": Sends actions
```

Sources: [experiments/Robot_arm/DDPG.py:24-45](), [experiments/2D_car/DDPG.py:24-47]()

### Essential Components

When implementing a custom environment, ensure the following components are properly defined:

1. **State Representation**:
   - Clear definition of state dimensions and meaning
   - Normalization of state values when appropriate
   - Consistent structure across reset and step methods

2. **Action Space**:
   - Well-defined boundaries for continuous actions
   - Clear mapping between actions and environment effects
   - Support for appropriate exploration mechanisms

3. **Reward Function**:
   - Informative gradients for learning progress
   - Balance between sparse and dense rewards
   - Alignment with the ultimate goal of the task

4. **Termination Conditions**:
   - Clear criteria for episode ending
   - Maximum episode length limit
   - Success and failure conditions

By following these guidelines, new custom environments can be readily integrated with the existing reinforcement learning algorithms in the codebase.

Sources: [experiments/Robot_arm/DDPG.py:1-17](), [experiments/2D_car/DDPG.py:1-18]()

## Summary

Advanced custom environments in this codebase provide challenging testbeds for reinforcement learning algorithms, particularly those dealing with continuous control problems. They follow a consistent interface that enables algorithm reuse across different environments, while providing environment-specific features that test different aspects of learning.

By combining custom environments like the Robot Arm and 2D Car with complex OpenAI Gym environments like BipedalWalker, the codebase demonstrates comprehensive approaches to solving difficult reinforcement learning problems using algorithms such as DDPG and A3C.

---

# Page: Implementation Patterns and Best Practices

# Implementation Patterns and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/10_A3C/A3C_discrete_action.py](contents/10_A3C/A3C_discrete_action.py)
- [contents/12_Proximal_Policy_Optimization/DPPO.py](contents/12_Proximal_Policy_Optimization/DPPO.py)
- [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py](contents/12_Proximal_Policy_Optimization/discrete_DPPO.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)
- [experiments/Robot_arm/DPPO.py](experiments/Robot_arm/DPPO.py)

</details>



This document provides an overview of the common architectural patterns, implementation strategies, and best practices used throughout the reinforcement learning algorithms in this repository. It aims to help developers understand the design choices and conventions that make these implementations effective and consistent.

For information about specific algorithm implementations, refer to their respective wiki pages in the [Core Reinforcement Learning Algorithms](#2) section.

## 1. Key Architectural Patterns

The repository follows several consistent design patterns across different algorithm implementations to maintain code quality and improve readability.

### 1.1 Actor-Critic Architecture

Many advanced algorithms in this repository use the Actor-Critic architecture, which combines policy-based and value-based methods by using two networks:

1. **Actor Network**: Responsible for selecting actions based on the current policy
2. **Critic Network**: Evaluates the quality of actions by estimating value functions

```mermaid
flowchart LR
    subgraph "Actor-Critic Architecture"
        S["State"] --> A["Actor Network"]
        S --> C["Critic Network"]
        A --> Action["Action"]
        Action --> Environment["Environment"]
        Environment --> R["Reward"]
        Environment --> S_["Next State"]
        S_ --> C
        R --> C
        C --> TD["TD Error"]
        TD --> A
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:42-107](), [contents/10_A3C/A3C_discrete_action.py:42-103]()

### 1.2 Experience Replay

Used in off-policy algorithms to store and randomly sample past experiences, breaking correlations between consecutive samples and improving learning stability.

```mermaid
flowchart LR
    subgraph "Experience Replay"
        A["Agent Interaction"] --> Store["Store Transition"]
        Store --> Memory["Experience Memory"]
        Memory --> Sample["Random Sampling"]
        Sample --> Training["Network Training"]
        Training --> A
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:178-193](), [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:178-196]()

### 1.3 Target Networks

Many algorithms use separate target networks to provide stable learning targets, with two primary update strategies:

#### Hard Update
Replace target network parameters periodically:
```mermaid
flowchart LR
    subgraph "Hard Update"
        E["Evaluation Network"] --> |"Copy every N steps"| T["Target Network"]
    end
```

#### Soft Update
Gradually update target network parameters:
```mermaid
flowchart LR
    subgraph "Soft Update"
        E["Evaluation Network"] --> |"θ_target = τ*θ_eval + (1-τ)*θ_target"| T["Target Network"]
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:62-67](), [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:62-63]()

### 1.4 Distributed Training 

For more computationally intensive algorithms, the repository implements distributed training using multiple parallel workers:

```mermaid
flowchart TD
    subgraph "Distributed Training"
        G["Global Network"] <--> |"Parameter Synchronization"| W1["Worker 1"]
        G <--> |"Parameter Synchronization"| W2["Worker 2"]
        G <--> |"Parameter Synchronization"| W3["Worker 3"]
        G <--> |"Parameter Synchronization"| W4["Worker N"]
        
        W1 --> |"Experiences"| E1["Environment 1"]
        W2 --> |"Experiences"| E2["Environment 2"]
        W3 --> |"Experiences"| E3["Environment 3"]
        W4 --> |"Experiences"| E4["Environment N"]
        
        E1 --> |"States, Rewards"| W1
        E2 --> |"States, Rewards"| W2
        E3 --> |"States, Rewards"| W3
        E4 --> |"States, Rewards"| W4
    end
```

Sources: [contents/10_A3C/A3C_discrete_action.py:106-165](), [contents/12_Proximal_Policy_Optimization/DPPO.py:103-159]()

## 2. Implementation Strategies

### 2.1 Neural Network Architecture

Standard neural network architectures are used consistently across implementations:

```mermaid
flowchart LR
    subgraph "Common Network Architecture"
        Input["Input Layer (State)"] --> Hidden1["Hidden Layer 1 (Dense + ReLU)"]
        Hidden1 --> Hidden2["Hidden Layer 2 (Dense + ReLU)"]
        
        subgraph "Actor Output Options"
            Hidden2 --> |"Discrete Actions"| SoftmaxOut["Softmax Output"]
            Hidden2 --> |"Continuous Actions"| TanhOut["Tanh Output"]
            Hidden2 --> |"Continuous Actions with Distribution"| MuSigma["µ and σ (Normal Distribution)"]
        end
        
        subgraph "Critic Output"
            Hidden2 --> VOut["Value Output (Linear)"]
        end
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:69-80](), [contents/10_A3C/A3C_discrete_action.py:81-91](), [contents/12_Proximal_Policy_Optimization/DPPO.py:84-91]()

### 2.2 Action Space Handling

The implementations handle different action spaces with specialized techniques:

#### Discrete Action Spaces
```mermaid
flowchart LR
    subgraph "Discrete Action Handling"
        Network["Policy Network"] --> Probs["Action Probabilities"]
        Probs --> |"argmax() or sampling"| Action["Discrete Action"]
    end
```

#### Continuous Action Spaces
```mermaid
flowchart LR
    subgraph "Continuous Action Handling"
        Network["Policy Network"] --> Output["Continuous Output"]
        Output --> |"Tanh + Scale to Bounds"| Action["Bounded Action"]
        
        Network2["Distribution Network"] --> |"For stochastic policies"| MuSigma["µ and σ"]
        MuSigma --> |"Sample from distribution"| Sample["Sampled Action"]
        Sample --> |"Clip to bounds"| Action
    end
```

Sources: [contents/10_A3C/A3C_discrete_action.py:99-103](), [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:92-94](), [contents/12_Proximal_Policy_Optimization/DPPO.py:93-96]()

### 2.3 Exploration Strategies

Several exploration strategies are employed to balance exploration and exploitation:

```mermaid
flowchart TD
    subgraph "Exploration Strategies"
        direction LR
        EpsilonGreedy["ε-greedy\n(DQN, Q-learning)"]
        ActionNoise["Action Noise\n(DDPG)"]
        EntropyRegularization["Entropy Regularization\n(A3C, PPO)"]
        StochasticPolicy["Stochastic Policy Sampling\n(PPO, PG)"]
        Curiosity["Curiosity-Driven\n(Intrinsic Motivation)"]
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:242](), [contents/10_A3C/A3C_discrete_action.py:63-67](), [contents/12_Proximal_Policy_Optimization/DPPO.py:93-96]()

## 3. Code Organization Patterns

### 3.1 Algorithm Class Structure

Most algorithm implementations follow a similar class structure pattern:

```mermaid
classDiagram
    class AlgorithmBaseClass {
        +__init__(hyperparameters)
        +choose_action(state)
        +learn(experience)
        -_build_network()
    }
    
    class EnvironmentWrapper {
        +reset()
        +step(action)
        +render()
    }
    
    class Memory {
        +store_transition(s, a, r, s_next)
        +sample(batch_size)
    }
    
    class Worker {
        +work()
    }
    
    AlgorithmBaseClass --> Memory : uses
    AlgorithmBaseClass --> EnvironmentWrapper : interacts with
    Worker --> AlgorithmBaseClass : uses
    Worker --> EnvironmentWrapper : interacts with
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:43-112](), [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:35-111](), [contents/10_A3C/A3C_discrete_action.py:42-103]()

### 3.2 File Organization

The repository organizes code in a consistent manner across algorithms:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        contents["contents/"] --> AlgFolders["Algorithm Folders"]
        AlgFolders --> MainPy["Main Algorithm Implementation (.py)"]
        AlgFolders --> EnvPy["Environment Definitions (.py)"]
        AlgFolders --> VariantsPy["Algorithm Variants (.py)"]
        
        experiments["experiments/"] --> CustomEnvs["Custom Environments"]
        CustomEnvs --> EnvImplementation["Environment Implementation"]
        CustomEnvs --> SolverImplementation["Solver Implementation"]
    end
```

Sources: [README.md:18-42]()

## 4. Algorithm-Specific Implementation Patterns

### 4.1 Value-Based Methods

Value-based methods like DQN and its variants focus on estimating action-value functions:

```mermaid
flowchart LR
    subgraph "Value-Based Method Pattern"
        S["State"] --> QNet["Q-Network"]
        QNet --> QValues["Q-Values"]
        QValues --> |"max or ε-greedy"| A["Action"]
        A --> Env["Environment"]
        Env --> |"Reward, Next State"| Memory["Experience Memory"]
        Memory --> |"Mini-batch"| QNet
    end
```

### 4.2 Policy-Based Methods

Policy-based methods like Policy Gradient and PPO directly optimize policy functions:

```mermaid
flowchart LR
    subgraph "Policy-Based Method Pattern"
        S["State"] --> PolicyNet["Policy Network"]
        PolicyNet --> |"Probability Distribution"| A["Action"]
        A --> Env["Environment"]
        Env --> |"Reward, Next State"| Episode["Episode Buffer"]
        Episode --> |"Policy Update"| PolicyNet
    end
```

### 4.3 Actor-Critic Methods

Actor-Critic methods like A3C and DDPG combine value and policy optimization:

```mermaid
flowchart LR
    subgraph "Actor-Critic Method Pattern"
        S["State"] --> Actor["Actor Network"]
        S --> Critic["Critic Network"]
        Actor --> |"Action"| Env["Environment"]
        Env --> |"Reward, Next State"| S_["Next State"]
        S_ --> Critic
        Critic --> |"Value Estimate"| Advantage["Advantage Calculation"]
        Advantage --> |"Actor Update"| Actor
        Advantage --> |"Critic Update"| Critic
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:42-107](), [contents/10_A3C/A3C_discrete_action.py:42-103](), [contents/12_Proximal_Policy_Optimization/DPPO.py:35-66]()

## 5. Optimization Techniques

### 5.1 Loss Functions

The repository employs various loss functions for different algorithms:

| Algorithm Type | Network | Loss Function | Implementation |
|---------------|---------|---------------|----------------|
| Value-Based | Q-Network | Mean Squared TD Error | `tf.losses.mean_squared_error(q_target, q)` |
| Policy Gradient | Policy Network | Policy Gradient Loss | `-tf.reduce_mean(log_prob * advantage)` |
| Actor-Critic (Actor) | Actor | Policy Gradient Loss with Entropy | `-tf.reduce_mean(log_prob * advantage + entropy_beta * entropy)` |
| Actor-Critic (Critic) | Critic | Mean Squared TD Error | `tf.reduce_mean(tf.square(td_error))` |
| PPO | Policy Network | Clipped Surrogate Objective | `-tf.reduce_mean(tf.minimum(ratio * advantage, tf.clip_by_value(ratio, 1-epsilon, 1+epsilon) * advantage))` |

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:134-135](), [contents/10_A3C/A3C_discrete_action.py:61-67](), [contents/12_Proximal_Policy_Optimization/DPPO.py:60-62]()

### 5.2 Gradient-Based Optimization

Standard optimization algorithms used across the repository:

```mermaid
flowchart TD
    subgraph "Common Optimizers"
        direction LR
        Adam["Adam"]
        RMSProp["RMSProp"]
        GradientDescent["Gradient Descent"]
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:105-106](), [contents/10_A3C/A3C_discrete_action.py:171-172](), [contents/12_Proximal_Policy_Optimization/DPPO.py:64-65]()

## 6. Hyperparameter Management

The repository handles hyperparameters at the top of each algorithm file:

```python
# Common hyperparameter patterns
GAMMA = 0.9                # Reward discount factor
LR_A = 0.001               # Learning rate for actor
LR_C = 0.002               # Learning rate for critic
EPSILON = 0.2              # For PPO clipping
MEMORY_CAPACITY = 10000    # Experience replay buffer size
BATCH_SIZE = 32            # Mini-batch size
```

Common hyperparameters across algorithms:

| Hyperparameter | Typical Range | Purpose |
|----------------|---------------|---------|
| GAMMA | 0.9-0.99 | Reward discount factor |
| Learning Rates | 0.0001-0.001 | Network update rates |
| Batch Size | 32-128 | Training batch size |
| Epsilon (ε) | 0.1-0.2 | Exploration or clipping parameter |
| TAU | 0.01-0.001 | Target network soft update rate |
| Memory Capacity | 1000-100000 | Replay buffer size |

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:23-35](), [contents/10_A3C/A3C_discrete_action.py:23-35](), [contents/12_Proximal_Policy_Optimization/DPPO.py:22-34]()

## 7. Best Practices

### 7.1 Code Consistency

The repository maintains consistent implementation patterns across algorithms:

1. **Modular Design**: Separating environment, agent, and memory components
2. **Common API**: Standard methods like `choose_action()`, `learn()`, `store_transition()`
3. **Hyperparameter Placement**: Defined at the top of files for easy adjustment

### 7.2 Algorithm Implementation Lifecycle

```mermaid
flowchart TD
    subgraph "Algorithm Implementation Lifecycle"
        direction TB
        Init["1. Initialize Networks\nand Parameters"] --> Choose["2. Choose Actions\nBased on Policy"]
        Choose --> Interact["3. Interact with\nEnvironment"]
        Interact --> Store["4. Store Experiences\nin Memory"]
        Store --> Sample["5. Sample Batches\nfrom Memory"]
        Sample --> Compute["6. Compute\nLoss Functions"]
        Compute --> Update["7. Update Networks\nwith Gradients"]
        Update --> Choose
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:214-265](), [contents/10_A3C/A3C_discrete_action.py:112-165](), [contents/12_Proximal_Policy_Optimization/DPPO.py:103-159]()

### 7.3 Distributed Training Patterns

For distributed algorithms like A3C and DPPO, a common pattern emerges:

```mermaid
flowchart TD
    subgraph "Distributed Training Pattern"
        direction TB
        Init["Initialize Global Networks"] --> Workers["Create Worker Threads"]
        Workers --> Parallel["Run Workers in Parallel"]
        Parallel --> Collect["Collect Experiences from Workers"]
        Collect --> Update["Update Global Network"]
        Update --> Sync["Synchronize Worker Networks"]
        Sync --> Parallel
    end
```

Sources: [contents/10_A3C/A3C_discrete_action.py:167-199](), [contents/12_Proximal_Policy_Optimization/DPPO.py:154-172](), [experiments/Robot_arm/DPPO.py:162-182]()

## 8. Common Issues and Troubleshooting

### 8.1 Training Instability

Many reinforcement learning algorithms can be unstable during training. Common solutions implemented in the repository:

1. **Target Networks**: Separate networks for stable learning targets
2. **Experience Replay**: Breaking correlation between consecutive samples
3. **Gradient Clipping**: Preventing too large updates
4. **Learning Rate Scheduling**: Reducing learning rates over time

### 8.2 Exploration-Exploitation Balance

Various techniques are used to balance exploration and exploitation:

1. **Epsilon-Greedy**: Gradually reducing random action probability
2. **Noise on Actions**: Adding noise to continuous actions (e.g., in DDPG)
3. **Entropy Regularization**: Encouraging action distribution entropy (A3C, PPO)

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:242](), [contents/10_A3C/A3C_discrete_action.py:63-67]()

## 9. Environment Interface Patterns

The repository maintains a consistent interface for interacting with environments:

```mermaid
flowchart LR
    subgraph "Environment Interface"
        Reset["env.reset()"] --> |"Initial State"| Agent["Agent"]
        Agent --> |"agent.choose_action(state)"| Action["Action"]
        Action --> |"env.step(action)"| Step["Environment Step"]
        Step --> |"Next State, Reward, Done"| Agent
    end
```

Sources: [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:232-248](), [contents/10_A3C/A3C_discrete_action.py:117-123](), [contents/12_Proximal_Policy_Optimization/DPPO.py:115-123]()

## 10. Summary

The reinforcement learning implementations in this repository follow consistent, well-structured patterns that make the code maintainable and understandable. By understanding these implementation patterns and best practices, developers can:

1. More easily understand the existing algorithms
2. Adapt the implementations for new problems
3. Implement new algorithms following the same conventions
4. Extend the functionality with consistent coding style

These patterns demonstrate effective ways to implement reinforcement learning algorithms while maintaining good software engineering practices.