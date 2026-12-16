<!-- source: DeepWiki mcp.deepwiki.com · repo vmayoral/basic_reinforcement_learning · page 3 Tutorials · fetched 2026-12-07 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tutorial11/README.md](tutorial11/README.md)
- [tutorial11/README.tex.md](tutorial11/README.tex.md)
- [tutorial11/code/cross_entropy_method.py](tutorial11/code/cross_entropy_method.py)
- [tutorial11/code/enjoy_mountaincar_dqn.py](tutorial11/code/enjoy_mountaincar_dqn.py)
- [tutorial11/trial.tex.md](tutorial11/trial.tex.md)
- [tutorial13/README.tex.md](tutorial13/README.tex.md)
- [tutorial15/README.tex.md](tutorial15/README.tex.md)

</details>



This section provides a structured learning path through the repository's comprehensive tutorial collection, designed to take learners from basic reinforcement learning concepts to state-of-the-art implementations. The tutorials progress systematically from tabular methods in simple environments to deep neural network-based approaches and real-world robotics applications.

For implementation details about specific algorithms covered in these tutorials, see [Core Algorithms](#2). For practical guidance on running and evaluating the code, see [Implementation Guide](#4).

## Learning Progression Overview

The tutorials are organized into a carefully designed progression that builds foundational knowledge before advancing to complex topics. This learning path ensures students develop both theoretical understanding and practical implementation skills.

```mermaid
graph TD
    START["Start Learning RL"] --> BASIC["Tutorial 1: Q-Learning<br/>Cellular World Simulation"]
    BASIC --> ALG_COMP["Tutorial 2: SARSA<br/>Algorithm Comparison"]
    ALG_COMP --> GYM_INTRO["Tutorial 3: OpenAI Gym<br/>Environment Exploration"]
    GYM_INTRO --> BASIC_GYM["Tutorial 4: Q-Learning in Gym<br/>Standard Environments"]
    BASIC_GYM --> DEEP_Q["Tutorial 5: Deep Q-Learning<br/>Neural Network Q-Functions"]
    
    DEEP_Q --> CONV_DQN["Tutorial 6: Convolutional DQN<br/>Image-based Learning"]
    DEEP_Q --> ROBOT["Tutorial 7: ROS & Gazebo<br/>Robotics Integration"]
    
    CONV_DQN --> DDPG_TUT["Tutorial 9: DDPG<br/>Continuous Control"]
    ROBOT --> DDPG_TUT
    
    DDPG_TUT --> POLICY["Tutorial 12: Policy Gradients<br/>REINFORCE & Actor-Critic"]
    
    POLICY --> COMPREHENSIVE["Tutorial 11: Deep RL Bootcamp<br/>Complete Algorithm Survey"]
    COMPREHENSIVE --> BENCHMARKING["Tutorial 14: Benchmarking<br/>Algorithm Performance Comparison"]
    
    subgraph "Complexity Levels"
        BEGINNER["Beginner<br/>Tabular Methods"]
        INTERMEDIATE["Intermediate<br/>Deep Learning"]
        ADVANCED_LEVEL["Advanced<br/>State-of-the-Art"]
    end
    
    BASIC --> BEGINNER
    DEEP_Q --> INTERMEDIATE
    COMPREHENSIVE --> ADVANCED_LEVEL
```

Sources: [README.md:9-24](), [tutorial11/README.md:6-17]()

## Tutorial Implementation Structure

The tutorials utilize a consistent structure that connects learning environments with algorithm implementations and evaluation tools.

```mermaid
graph TB
    subgraph "Tutorial Components"
        ENVS["Environments<br/>cellular_world, OpenAI Gym, Gazebo"]
        ALGOS["Algorithm Implementations<br/>q_learning, dqn, ddpg, policy_gradient"]
        TRAIN["Training Scripts<br/>train_*.py, run_*.py"]
        EVAL["Evaluation Tools<br/>enjoy_*.py, benchmark_*.py"]
    end
    
    subgraph "Tutorial 1-2: Foundation"
        T1["cellular_world.py<br/>QWorld class"]
        T2["sarsa_world.py<br/>SARSA implementation"]
    end
    
    subgraph "Tutorial 3-6: Gym Integration"
        T3["gym_exploration.py<br/>Environment testing"]
        T4["q_learning_gym.py<br/>Tabular methods"]
        T5["dqn_cartpole.py<br/>Deep Q-Networks"]
        T6["dqn_atari.py<br/>Convolutional DQN"]
    end
    
    subgraph "Tutorial 7,9: Advanced Methods"
        T7["ros_gazebo_integration<br/>Real robotics"]
        T9["ddpg_pendulum.py<br/>Continuous control"]
    end
    
    subgraph "Tutorial 11-14: Comprehensive"
        T11["bootcamp_lessons<br/>All major algorithms"]
        T12["policy_gradients<br/>REINFORCE, Actor-Critic"]
        T14["benchmark_suite<br/>Performance comparison"]
    end
    
    ENVS --> T1
    ENVS --> T3
    ENVS --> T7
    
    ALGOS --> T2
    ALGOS --> T5
    ALGOS --> T9
    ALGOS --> T11
    
    TRAIN --> T4
    TRAIN --> T6
    TRAIN --> T12
    
    EVAL --> T14
```

Sources: [README.md:10-23](), [tutorial11/README.md:1-17]()

## Basic Tutorials

### Tutorial 1: Q-Learning Foundation
Introduces core reinforcement learning concepts using a simple cellular world environment where an agent learns to navigate from a cat to cheese while avoiding a mouse.

**Key Concepts:**
- Q-table representation
- Bellman equation implementation  
- Exploration vs exploitation (ε-greedy)
- Temporal difference learning

**Environment:** Custom cellular world simulation with discrete states
**Algorithm:** Tabular Q-learning with lookup tables

### Tutorial 2: SARSA Algorithm
Extends the foundation by implementing SARSA (State-Action-Reward-State-Action) and comparing it directly with Q-learning to demonstrate on-policy vs off-policy learning differences.

**Key Concepts:**
- On-policy learning mechanics
- SARSA update rule implementation
- Algorithmic comparison methodology
- Performance analysis techniques

**Environment:** Same cellular world for direct comparison
**Algorithm:** Tabular SARSA implementation

Sources: [README.md:10-11]()

## Deep Learning Tutorials  

### Tutorial 3: OpenAI Gym Exploration
Transitions from custom environments to standardized benchmarks, introducing the OpenAI Gym ecosystem and its interface patterns.

**Key Concepts:**
- Gym environment API (`make()`, `step()`, `reset()`)
- Observation and action space analysis
- Environment wrapper patterns
- Rendering and visualization

**Environments:** CartPole-v0, MountainCar-v0, various Atari games

### Tutorial 4: Q-Learning in Gym
Applies tabular Q-learning methods to standard Gym environments, demonstrating the transition from custom to standardized environments.

**Key Concepts:**
- State discretization techniques
- Scaling tabular methods
- Environment-specific adaptations
- Performance benchmarking basics

### Tutorial 5: Deep Q-Learning (DQN)
Introduces neural network function approximation, marking the transition from tabular to deep reinforcement learning methods.

**Key Concepts:**
- Neural network Q-function approximation
- Experience replay buffers
- Target network stabilization
- Loss function formulation

**Implementation:** DQN with experience replay and target networks
**Environment:** CartPole-v0 and similar discrete control tasks

### Tutorial 6: Deep Convolutional Q-Learning
Extends DQN to high-dimensional visual input, demonstrating convolutional architectures for processing raw pixel observations.

**Key Concepts:**
- Convolutional neural network architectures
- Image preprocessing pipelines
- Frame stacking techniques  
- Visual feature learning

**Environment:** Atari games with pixel observations
**Architecture:** Convolutional layers + fully connected Q-network

Sources: [README.md:12-15](), [tutorial11/README.md:119-155]()

## Policy Methods Tutorials

### Tutorial 9: Deep Deterministic Policy Gradients (DDPG)
Introduces actor-critic methods and continuous action spaces through DDPG implementation.

**Key Concepts:**
- Actor-critic architecture design
- Continuous action space handling
- Deterministic policy gradients
- Ornstein-Uhlenbeck noise processes

**Environment:** Pendulum-v0, continuous control tasks
**Architecture:** Separate actor and critic networks

### Tutorial 12: Policy Gradient Methods
Comprehensive coverage of policy gradient approaches, including REINFORCE and advantage actor-critic methods.

**Key Concepts:**
- REINFORCE algorithm implementation
- Baseline variance reduction
- Advantage function estimation
- Policy gradient theorem derivation

**Algorithms:** Vanilla Policy Gradient, Actor-Critic variants

Sources: [README.md:18,21](), [tutorial11/README.md:156-227]()

## Advanced Tutorials

### Tutorial 7: Robotics Integration
Demonstrates real-world application of RL through ROS and Gazebo integration, showing how to apply learned policies to physical robot systems.

**Key Concepts:**
- ROS integration patterns
- Gazebo simulation environment
- Robot hardware abstraction
- Sim-to-real transfer techniques

**Platforms:** Erle-Copter, Turtlebot
**Integration:** ROS topics, services, and action servers

### Tutorial 11: Deep RL Bootcamp Comprehensive Review
The most comprehensive tutorial, providing systematic coverage of all major RL algorithm families based on Berkeley's Deep RL Bootcamp curriculum.

**Lesson Structure:**
- **Lesson 1:** Exact solution methods (value/policy iteration)
- **Lesson 2:** Sampling-based approximations and function fitting  
- **Lesson 3:** Deep Q-Networks and variants
- **Lesson 4A-4B:** Policy gradients and REINFORCE
- **Lesson 5:** Advanced policy methods (TRPO, PPO)
- **Lesson 6:** Practical experimentation techniques

**Advanced Topics:**
- Distributional reinforcement learning
- Model-based RL approaches
- Neural episodic control
- Hierarchical reinforcement learning

### Tutorial 14: Benchmarking Suite
Provides systematic methodology for comparing algorithm performance across different environments and hyperparameter settings.

**Key Components:**
- Standardized evaluation protocols
- Performance metric definitions
- Statistical significance testing
- Hyperparameter sensitivity analysis

**Supported Algorithms:** DQN, PPO, TRPO, DDPG, VPG

Sources: [README.md:16,20,23](), [tutorial11/README.md:1-501]()

## Cross-Tutorial Algorithm Integration

The tutorials demonstrate how different algorithm families integrate and build upon each other through shared components and design patterns.

```mermaid
graph LR
    subgraph "Shared Components"
        REPLAY["Experience Replay<br/>tutorial5, tutorial6, tutorial9"]
        TARGET["Target Networks<br/>tutorial5, tutorial6, tutorial9"] 
        BASELINE["Baseline/Critic<br/>tutorial9, tutorial12, tutorial11"]
        EXPLORATION["Exploration Strategies<br/>all tutorials"]
    end
    
    subgraph "Algorithm Families"
        VALUE["Value-Based<br/>Q-Learning, DQN"]
        POLICY["Policy-Based<br/>REINFORCE, VPG, PPO"]
        ACTOR_CRITIC["Actor-Critic<br/>DDPG, A3C, PPO"]
    end
    
    subgraph "Tutorial Implementation"
        T1_2["Tutorials 1-2<br/>Tabular Methods"]
        T5_6["Tutorials 5-6<br/>Deep Q-Networks"] 
        T9_12["Tutorials 9,12<br/>Policy Gradients"]
        T11["Tutorial 11<br/>All Methods"]
    end
    
    VALUE --> REPLAY
    VALUE --> TARGET
    ACTOR_CRITIC --> REPLAY
    ACTOR_CRITIC --> TARGET
    ACTOR_CRITIC --> BASELINE
    POLICY --> BASELINE
    
    T1_2 --> VALUE
    T5_6 --> VALUE
    T9_12 --> POLICY
    T9_12 --> ACTOR_CRITIC
    T11 --> VALUE
    T11 --> POLICY  
    T11 --> ACTOR_CRITIC
```

Sources: [tutorial11/README.md:113-155,243-275](), [README.md:14-18]()

---

