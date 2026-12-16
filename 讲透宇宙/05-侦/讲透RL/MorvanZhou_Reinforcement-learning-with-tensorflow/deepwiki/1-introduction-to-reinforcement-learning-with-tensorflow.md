<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · page 1 Introduction to Reinforcement Learning with TensorFlow · fetched 2026-11-13 -->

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

