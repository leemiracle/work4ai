# Page: Overview

# Overview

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



## Purpose and Scope

This repository provides a comprehensive educational framework for learning reinforcement learning (RL) through hands-on implementation. The material progresses from fundamental tabular methods to state-of-the-art deep reinforcement learning techniques, with practical code examples and integration with popular frameworks like OpenAI Gym, ROS, and Gazebo.

The repository covers three main areas: core RL algorithm implementations, practical tutorials with working code, and benchmarking tools for comparing different approaches. For detailed coverage of specific algorithm families, see [Core Algorithms](#2). For robotics-specific applications, see [Robotics Integration](#5).

Sources: [README.md:1-37](), [tutorial11/README.md:1-500]()

## Repository Architecture

The repository is organized as a progressive learning system with 15 tutorials that build upon each other, complemented by comprehensive algorithm reviews and benchmarking tools.

### Tutorial Structure and Learning Path

```mermaid
graph TD
    T1[tutorial1] --> T2[tutorial2]
    T2 --> T3[tutorial3]
    T3 --> T4[tutorial4]
    T4 --> T5[tutorial5]
    T5 --> T6[tutorial6]
    T6 --> T7[tutorial7]
    T7 --> T9[tutorial9]
    T5 --> T11[tutorial11]
    T9 --> T12[tutorial12]
    T11 --> T14[tutorial14]
    T12 --> T14
    
    subgraph "Basic Methods"
        T1["tutorial1: Q-learning<br/>Cellular World"]
        T2["tutorial2: SARSA<br/>Algorithm Comparison"]
    end
    
    subgraph "OpenAI Gym Integration"
        T3["tutorial3: Exploring OpenAI Gym"]
        T4["tutorial4: Q-learning in Gym"]
    end
    
    subgraph "Deep Learning Methods"
        T5["tutorial5: Deep Q-Networks (DQN)"]
        T6["tutorial6: Deep Convolutional Q-learning"]
    end
    
    subgraph "Advanced Applications"
        T7["tutorial7: ROS & Gazebo Integration"]
        T9["tutorial9: DDPG"]
        T11["tutorial11: SOTA Review<br/>Deep RL Bootcamp"]
        T12["tutorial12: Policy Gradients"]
        T14["tutorial14: Benchmarking"]
    end
```

Sources: [README.md:9-25](), [tutorial11/README.md:6-17]()

### Algorithm Implementation Hierarchy

```mermaid
graph TB
    subgraph "Value-Based Methods"
        QL_TAB["Tabular Q-Learning<br/>tutorial1, tutorial2"]
        DQN_BASIC["Deep Q-Networks<br/>tutorial5, tutorial6"]
        DQN_ENJOY["enjoy_mountaincar_dqn.py"]
    end
    
    subgraph "Policy-Based Methods"
        VPG["Vanilla Policy Gradient<br/>tutorial12, tutorial15"]
        PPO["Proximal Policy Optimization<br/>tutorial11"]
        TRPO["Trust Region Policy Optimization<br/>tutorial11"]
    end
    
    subgraph "Actor-Critic Methods"
        DDPG_IMPL["Deep Deterministic Policy Gradients<br/>tutorial9"]
        AC["Actor-Critic<br/>tutorial12"]
    end
    
    subgraph "Advanced Techniques"
        GPS["Guided Policy Search<br/>tutorial10"]
        CEM["Cross Entropy Method<br/>cross_entropy_method.py"]
        BENCHMARK["Benchmarking Suite<br/>tutorial14"]
    end
    
    QL_TAB --> DQN_BASIC
    VPG --> PPO
    VPG --> TRPO
    AC --> DDPG_IMPL
    DQN_BASIC --> DQN_ENJOY
    CEM --> BENCHMARK
    PPO --> BENCHMARK
    TRPO --> BENCHMARK
    DDPG_IMPL --> BENCHMARK
```

Sources: [tutorial11/README.md:19-500](), [tutorial11/code/cross_entropy_method.py:1-73](), [tutorial11/code/enjoy_mountaincar_dqn.py:1-15]()

## Core Algorithm Families

The repository implements four major families of reinforcement learning algorithms, each with practical code examples and theoretical explanations.

### Value-Based Methods Implementation

```mermaid
graph LR
    subgraph "Tabular Methods"
        QL_ALGO["Q-Learning Algorithm<br/>tutorial1"]
        SARSA_ALGO["SARSA Algorithm<br/>tutorial2"]
        QVAL_ITER["Q-Value Iteration<br/>Bellman Equation"]
    end
    
    subgraph "Deep Learning Extensions"
        DQN_ALGO["Deep Q-Networks<br/>Experience Replay<br/>Target Networks"]
        DDQN["Double DQN<br/>Action Selection"]
        DUELING["Dueling DQN<br/>Value/Advantage Channels"]
    end
    
    subgraph "Mathematical Foundation"
        BELLMAN["Q*(s,a) = Σ P(s'|s,a)[R(s,a,s') + γ max Q*(s',a')]"]
        QTARGET["target = R(s,a,s') + γ max Q_k(s',a')"]
    end
    
    QL_ALGO --> DQN_ALGO
    SARSA_ALGO --> DQN_ALGO
    QVAL_ITER --> BELLMAN
    BELLMAN --> QTARGET
    DQN_ALGO --> DDQN
    DQN_ALGO --> DUELING
```

Sources: [tutorial11/README.md:23-155](), [tutorial11/README.tex.md:23-155]()

### Policy Gradient Methods Architecture

```mermaid
graph TD
    subgraph "Basic Policy Gradients"
        VPG_BASIC["Vanilla Policy Gradient<br/>REINFORCE Algorithm<br/>PolicyEstimator class"]
        BASELINE["Baseline Estimation<br/>ValueEstimator class<br/>Advantage Calculation"]
    end
    
    subgraph "Advanced Policy Methods"
        TRPO_IMPL["Trust Region Policy Optimization<br/>KL Constraint<br/>Conjugate Gradient"]
        PPO_IMPL["Proximal Policy Optimization<br/>L^CLIP objective<br/>SGD optimization"]
    end
    
    subgraph "Neural Network Architecture"
        NN_ARCH["num_hid_layers: 2<br/>hid_size: 64<br/>activation: tf.nn.tanh"]
        LINEAR_ARCH["Linear Classifier<br/>tf.contrib.layers.fully_connected<br/>activation_fn: None"]
    end
    
    VPG_BASIC --> BASELINE
    VPG_BASIC --> TRPO_IMPL
    VPG_BASIC --> PPO_IMPL
    LINEAR_ARCH --> NN_ARCH
    NN_ARCH --> PPO_IMPL
    NN_ARCH --> TRPO_IMPL
```

Sources: [tutorial11/README.md:156-295](), [tutorial15/README.tex.md:14-104]()

## Environment Integration System

The repository supports multiple environment types, from simple cellular worlds to complex robotics simulations.

### Environment and API Integration

```mermaid
graph LR
    subgraph "Simple Environments"
        CELLULAR["Cellular World<br/>Cat-Mouse-Cheese<br/>tutorial1"]
        CLIFF["Cliff Walking<br/>tutorial2"]
    end
    
    subgraph "OpenAI Gym Environments"
        CARTPOLE["CartPole-v0<br/>gym.make('CartPole-v0')"]
        MOUNTAIN["MountainCar-v0<br/>mountaincar_model.pkl"]
        PENDULUM["Pendulum-v0<br/>Continuous Control"]
    end
    
    subgraph "Robotics Integration"
        GAZEBO["Gazebo Simulator<br/>tutorial7"]
        ROS_INT["ROS Integration<br/>Robot Communication"]
    end
    
    subgraph "API Interfaces"
        GYM_API["env.reset()<br/>env.step(action)<br/>env.render()"]
        LOAD_MODEL["deepq.load()<br/>act(obs[None])[0]"]
    end
    
    CARTPOLE --> GYM_API
    MOUNTAIN --> GYM_API
    MOUNTAIN --> LOAD_MODEL
    PENDULUM --> GYM_API
    GAZEBO --> ROS_INT
```

Sources: [tutorial11/code/enjoy_mountaincar_dqn.py:4-14](), [tutorial11/code/cross_entropy_method.py:6-7]()

## Training and Evaluation Infrastructure

The repository provides comprehensive training scripts and evaluation tools for different RL algorithms.

### Training Script Organization

| Algorithm | Training Script | Environment | Key Features |
|-----------|----------------|-------------|--------------|
| Deep Q-Networks | `enjoy_mountaincar_dqn.py` | MountainCar-v0 | Model loading, episode evaluation |
| Cross Entropy Method | `cross_entropy_method.py` | CartPole-v0 | Parameter evolution, gaussian sampling |
| Policy Gradients | Various tutorial implementations | Multiple | Actor-critic architecture |
| DDPG | tutorial9 implementation | Continuous control | Actor-critic with experience replay |

### Evaluation and Benchmarking System

```mermaid
graph TB
    subgraph "Evaluation Scripts"
        ENJOY_DQN["enjoy_mountaincar_dqn.py<br/>Episode reward tracking<br/>Model loading from .pkl"]
        CEM_EVAL["cross_entropy_method.py<br/>noisy_evaluation()<br/>Parameter ranking"]
    end
    
    subgraph "Performance Metrics"
        REWARD_SUM["reward_sum calculation<br/>Episode-based evaluation"]
        RUNNING_REWARD["running_reward tracking<br/>Exponential moving average"]
        RANKINGS["np.argsort(reward_sums)<br/>Top vector selection"]
    end
    
    subgraph "Benchmarking Features"
        COMPARISON["Algorithm comparison<br/>tutorial14"]
        HYPERPARAMS["Hyperparameter analysis<br/>Parameter sensitivity"]
    end
    
    ENJOY_DQN --> REWARD_SUM
    CEM_EVAL --> REWARD_SUM
    CEM_EVAL --> RUNNING_REWARD
    CEM_EVAL --> RANKINGS
    REWARD_SUM --> COMPARISON
    RUNNING_REWARD --> COMPARISON
```

Sources: [tutorial11/code/enjoy_mountaincar_dqn.py:1-15](), [tutorial11/code/cross_entropy_method.py:13-72]()

## Implementation Standards and Best Practices

The repository follows consistent implementation patterns across different algorithms, with detailed theoretical explanations accompanying practical code.

### Common Implementation Patterns

- **Neural Network Architecture**: Most advanced methods use 2 hidden layers with 64 neurons and `tf.nn.tanh` activation
- **Experience Replay**: Implemented in DQN variants for better data efficiency
- **Target Networks**: Used to stabilize training in value-based methods
- **Baseline Estimation**: Standard practice in policy gradient methods for variance reduction

### Mathematical Foundations

Key equations are implemented throughout the codebase:

- **Bellman Equation**: `Q*(s,a) = Σ P(s'|s,a)[R(s,a,s') + γ max Q*(s',a')]`
- **Policy Gradient**: `∇θ log π(at|st,θ) Ât` for advantage-weighted updates
- **Cross Entropy Method**: Gaussian parameter evolution with elite selection

Sources: [tutorial11/README.md:295-500](), [tutorial15/README.tex.md:55-104]()

This educational framework provides a complete learning path from basic RL concepts to state-of-the-art implementations, with practical code examples and comprehensive benchmarking tools for comparing different approaches.

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/README.md](tutorial11/README.md)
- [tutorial11/README.tex.md](tutorial11/README.tex.md)
- [tutorial11/code/cross_entropy_method.py](tutorial11/code/cross_entropy_method.py)
- [tutorial11/code/enjoy_mountaincar_dqn.py](tutorial11/code/enjoy_mountaincar_dqn.py)
- [tutorial11/code/train_cartpole_pg.py](tutorial11/code/train_cartpole_pg.py)
- [tutorial11/trial.tex.md](tutorial11/trial.tex.md)
- [tutorial12/README.tex.md](tutorial12/README.tex.md)
- [tutorial12/code/plotting.py](tutorial12/code/plotting.py)
- [tutorial12/code/train_cartpole_pg.py](tutorial12/code/train_cartpole_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg.py](tutorial12/code/train_mountaincar_continuous_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg_baselines.py](tutorial12/code/train_mountaincar_continuous_pg_baselines.py)

</details>



This document provides an overview of the main reinforcement learning algorithm families implemented in this repository. It covers the theoretical foundations, algorithmic approaches, and code implementations for value-based methods, policy-based methods, actor-critic methods, and advanced techniques.

For detailed implementation guidance and training procedures, see [Implementation Guide](#4). For specific tutorial walkthroughs, see [Tutorials](#3).

## Algorithm Taxonomy

The repository implements reinforcement learning algorithms across four major categories, each addressing different aspects of the exploration-exploitation tradeoff and function approximation challenges:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"]
    
    RL --> VALUE["Value-Based Methods"]
    RL --> POLICY["Policy-Based Methods"]  
    RL --> AC["Actor-Critic Methods"]
    RL --> ADV["Advanced Methods"]
    
    VALUE --> TABULAR["Tabular Q-Learning"]
    VALUE --> DQN["Deep Q-Networks"]
    VALUE --> SARSA["SARSA"]
    
    POLICY --> REINFORCE["REINFORCE"]
    POLICY --> VPG["Vanilla Policy Gradient"]
    POLICY --> PPO["Proximal Policy Optimization"]
    POLICY --> TRPO["Trust Region Policy Optimization"]
    
    AC --> BASIC_AC["Basic Actor-Critic"]
    AC --> DDPG["Deep Deterministic Policy Gradients"]
    AC --> A3C["Advantage Actor-Critic"]
    
    ADV --> GPS["Guided Policy Search"]
    ADV --> DIST["Distributional RL"]
    ADV --> MODEL["Model-Based RL"]
```

Sources: [tutorial11/README.tex.md:1-500](), [tutorial12/README.tex.md:1-173]()

## Algorithm Implementation Overview

The following diagram maps the theoretical algorithms to their concrete implementations in the codebase:

```mermaid
graph LR
    subgraph "Value-Based Implementations"
        TABULAR_Q["tabular_q_learning"]
        DQN_IMPL["train_cartpole_dqn.py"]
        ENJOY_DQN["enjoy_mountaincar_dqn.py"]
    end
    
    subgraph "Policy-Based Implementations"
        PG_CART["train_cartpole_pg.py"]
        PG_MOUNT["train_mountaincar_continuous_pg.py"]
        VPG_BASE["baselines.vpg"]
        CEM["cross_entropy_method.py"]
    end
    
    subgraph "Training Infrastructure"
        TRAIN_PPO["train_ppo1.py, train_ppo2.py"]
        TRAIN_TRPO["train_trpo.py"]
        TRAIN_DDPG["train_ddpg.py"]
        TRAIN_VPG["train_vpg.py"]
    end
    
    subgraph "Core Classes"
        POLICY_EST["PolicyEstimator"]
        VALUE_EST["ValueEstimator"]
        POLICY_GRAD["policy_gradient()"]
        VALUE_GRAD["value_gradient()"]
    end
    
    PG_CART --> POLICY_GRAD
    PG_CART --> VALUE_GRAD
    PG_MOUNT --> POLICY_EST
    PG_MOUNT --> VALUE_EST
```

Sources: [tutorial11/code/train_cartpole_pg.py:1-259](), [tutorial12/code/train_mountaincar_continuous_pg.py:1-367](), [tutorial11/code/enjoy_mountaincar_dqn.py:1-15]()

## Core Algorithm Formulations

### Bellman Equation Foundation

All value-based methods are built on the Bellman equation for optimal Q-values:

$$Q^*(s,a) = \sum_{s'} P(s' | s,a) \cdot (R(s,a,s') + \gamma \max_{a'} Q^* (s',a'))$$

The Q-value iteration algorithm implements this through iterative updates:

$$Q_{k+1}(s,a) = \sum_{s'} P(s' | s,a) \cdot (R(s,a,s') + \gamma \max_{a'} Q_k (s',a'))$$

Sources: [tutorial11/README.tex.md:36-44]()

### Policy Gradient Foundation

Policy-based methods optimize the expected return directly:

$$J(\theta) = E\left\{\sum_{k=0}^{H}\gamma \cdot r_{k}\right\}$$

Using the REINFORCE gradient estimator:

$$\nabla_{\theta}J(\theta) = E\left\{\nabla_{\theta}\log p_{\theta}(\tau) r(\tau)\right\}$$

Sources: [tutorial12/README.tex.md:16-68]()

## Algorithm Categories

### Value-Based Methods
These methods learn value functions to estimate the expected return from states or state-action pairs. For detailed coverage including tabular Q-learning, SARSA, and Deep Q-Networks, see [Value-Based Methods](#2.1).

Key implementations:
- `tabular_q_learning`: Classical Q-learning for discrete environments
- `DQN`: Deep Q-Networks with experience replay and target networks
- `SARSA`: On-policy temporal difference learning

### Policy-Based Methods  
These methods directly optimize policy parameters using gradient-based approaches. For comprehensive coverage including REINFORCE, PPO, and TRPO, see [Policy-Based Methods](#2.2).

Key implementations:
- `train_cartpole_pg.py`: Vanilla Policy Gradient with baseline
- `PolicyEstimator`: Continuous action policy networks
- `train_ppo1.py`, `train_ppo2.py`: Proximal Policy Optimization variants

### Actor-Critic Methods
These methods combine value function approximation with direct policy optimization. For detailed analysis including DDPG and advantage estimation, see [Actor-Critic Methods](#2.3).

Key implementations:
- `PolicyEstimator` + `ValueEstimator`: Basic actor-critic architecture
- `train_ddpg.py`: Deep Deterministic Policy Gradients
- `train_vpg.py`: Vanilla Policy Gradient with critic

### Advanced Methods
These include sophisticated techniques like distributional RL, model-based approaches, and hierarchical methods. For cutting-edge algorithms and research directions, see [Advanced Methods](#2.4).

Key areas:
- Guided Policy Search (GPS)
- Distributional reinforcement learning (C51)
- Model-based reinforcement learning
- Hierarchical reinforcement learning

Sources: [tutorial11/README.tex.md:119-500](), [tutorial12/README.tex.md:44-151]()

## Implementation Architecture

The codebase follows a consistent pattern for algorithm implementation:

```mermaid
graph TD
    subgraph "Algorithm Structure"
        ENV["Environment Interface"]
        AGENT["Agent Implementation"]
        TRAIN["Training Loop"]
        EVAL["Evaluation"]
    end
    
    subgraph "Core Components"
        POLICY["Policy Network"]
        VALUE["Value Network"]  
        OPTIMIZER["Optimizer"]
        REPLAY["Experience Replay"]
    end
    
    ENV --> AGENT
    AGENT --> POLICY
    AGENT --> VALUE
    POLICY --> OPTIMIZER
    VALUE --> OPTIMIZER
    TRAIN --> AGENT
    TRAIN --> REPLAY
    EVAL --> AGENT
    
    subgraph "Specific Implementations"
        CARTPOLE["CartPole-v0"]
        MOUNTAIN["MountainCar"]
        ATARI["Atari Games"]
    end
    
    ENV --> CARTPOLE
    ENV --> MOUNTAIN  
    ENV --> ATARI
```

Sources: [tutorial11/code/train_cartpole_pg.py:131-234](), [tutorial12/code/train_mountaincar_continuous_pg.py:154-321]()

## Key Implementation Patterns

### Policy Gradient Implementation
The `policy_gradient()` function in [tutorial11/code/train_cartpole_pg.py:61-96]() demonstrates the standard pattern:

```python
def policy_gradient():
    with tf.variable_scope("policy"):
        params = tf.get_variable("policy_parameters",[4,2])
        state = tf.placeholder("float",[None,4])
        actions = tf.placeholder("float",[None,2])
        advantages = tf.placeholder("float",[None,1])
        # ... network definition and loss computation
```

### Value Function Implementation  
The `ValueEstimator` class in [tutorial12/code/train_mountaincar_continuous_pg.py:118-152]() shows the critic architecture:

```python
class ValueEstimator():
    def __init__(self, learning_rate=0.1, scope="value_estimator"):
        with tf.variable_scope(scope):
            self.state = tf.placeholder(tf.float32, [400], "state")
            self.target = tf.placeholder(dtype=tf.float32, name="target")
            # ... network implementation
```

### Training Loop Structure
The main training loop follows the pattern seen in [tutorial11/code/train_cartpole_pg.py:244-251]():

1. Collect trajectories by executing current policy
2. Compute returns and advantages  
3. Update value function (critic)
4. Update policy using policy gradient

Sources: [tutorial11/code/train_cartpole_pg.py:61-259](), [tutorial12/code/train_mountaincar_continuous_pg.py:67-152]()

---

# Page: Value-Based Methods

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/rl_sarsa_q.gif](img/rl_sarsa_q.gif)
- [img/rl_sarsa_s.gif](img/rl_sarsa_s.gif)
- [tutorial1/README.md](tutorial1/README.md)
- [tutorial1/egoMouseLook.py](tutorial1/egoMouseLook.py)
- [tutorial1/qlearn_mod_random.py](tutorial1/qlearn_mod_random.py)
- [tutorial11/code/enjoy_cartpole_dqn.py](tutorial11/code/enjoy_cartpole_dqn.py)
- [tutorial11/code/train_cartpole_dqn.py](tutorial11/code/train_cartpole_dqn.py)
- [tutorial11/code/train_mountaincar_dqn.py](tutorial11/code/train_mountaincar_dqn.py)
- [tutorial2/README.md](tutorial2/README.md)
- [tutorial2/cliff_Q.py](tutorial2/cliff_Q.py)
- [tutorial2/cliff_S.py](tutorial2/cliff_S.py)
- [tutorial2/sarsa.pyc](tutorial2/sarsa.pyc)
- [tutorial5/README.md](tutorial5/README.md)
- [tutorial5/dqn-cartpole.py](tutorial5/dqn-cartpole.py)
- [tutorial5/dqn-mountaincar.py](tutorial5/dqn-mountaincar.py)
- [tutorial5/evolutionary-ann-cartpole.py](tutorial5/evolutionary-ann-cartpole.py)
- [tutorial5/tests/dq-learning-experience-gym.py](tutorial5/tests/dq-learning-experience-gym.py)
- [tutorial5/tests/dq-learning-gym.py](tutorial5/tests/dq-learning-gym.py)
- [worlds/cliff.txt](worlds/cliff.txt)
- [worlds/cliffs.txt](worlds/cliffs.txt)
- [worlds/grid.txt](worlds/grid.txt)

</details>



This page covers the implementation and progression of value-based reinforcement learning methods in the repository, from basic tabular Q-learning to sophisticated Deep Q-Networks (DQN). Value-based methods learn to estimate the value of state-action pairs and use these estimates to make optimal decisions. For policy-based approaches that directly learn action selection policies, see [Policy-Based Methods](#2.2).

## Overview

Value-based methods in this repository demonstrate a clear learning progression through four main tutorial implementations:

```mermaid
graph TD
    subgraph "Tutorial 1: Basic Q-Learning"
        TUT1["egoMouseLook.py"] --> QLEARN["qlearn_mod_random.py"]
        QLEARN --> CELLULAR["Cellular World Environment"]
    end
    
    subgraph "Tutorial 2: SARSA Comparison"
        TUT2Q["cliff_Q.py"] --> QLEARNCMP["Q-Learning Implementation"]
        TUT2S["cliff_S.py"] --> SARSA["SARSA Implementation"]
        QLEARNCMP --> CLIFF["Cliff Environment"]
        SARSA --> CLIFF
    end
    
    subgraph "Tutorial 5: Deep Q-Networks"
        DQN_CART["dqn-cartpole.py"] --> DEEPQ["DeepQ Class"]
        DQN_MOUNT["dqn-mountaincar.py"] --> DEEPQ
        DEEPQ --> MEMORY["Memory Class"]
        DEEPQ --> KERAS["Keras Neural Networks"]
    end
    
    subgraph "Tutorial 11: Advanced DQN"
        TRAIN_DQN["train_cartpole_dqn.py"] --> BASELINES["OpenAI Baselines"]
        ENJOY_DQN["enjoy_cartpole_dqn.py"] --> BASELINES
    end
    
    TUT1 --> TUT2Q
    TUT2Q --> DQN_CART
    DQN_CART --> TRAIN_DQN
```

Sources: [tutorial1/README.md:1-275](), [tutorial2/README.md:1-84](), [tutorial5/README.md:1-81](), [tutorial11/code/train_cartpole_dqn.py:1-44]()

## Tabular Q-Learning Implementation

### Core Algorithm Structure

The basic Q-learning implementation uses a tabular approach where Q-values are stored in a dictionary. The `QLearn` class in [tutorial1/qlearn_mod_random.py:4-64]() provides the foundation:

```mermaid
graph LR
    subgraph "QLearn Class Structure"
        INIT["__init__"] --> GETQ["getQ"]
        INIT --> LEARNQ["learnQ"] 
        INIT --> CHOOSE["chooseAction"]
        INIT --> LEARN["learn"]
        
        QDICT["self.q = {}"] --> GETQ
        PARAMS["epsilon, alpha, gamma"] --> INIT
        ACTIONS["self.actions"] --> CHOOSE
    end
    
    subgraph "Mouse Agent Integration"
        MOUSE["Mouse.update()"] --> CALCSTATE["calcState()"]
        MOUSE --> QLEARN_AI["self.ai.chooseAction()"]
        MOUSE --> QLEARN_LEARN["self.ai.learn()"]
    end
    
    CHOOSE --> QLEARN_AI
    LEARN --> QLEARN_LEARN
```

Sources: [tutorial1/qlearn_mod_random.py:4-56](), [tutorial1/egoMouseLook.py:71-173]()

### State Representation and Environment

The cellular world environment demonstrates how Q-learning handles discrete state spaces:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **State Calculation** | [tutorial1/egoMouseLook.py:117-129]() | `calcState()` method converts surrounding cells to tuple |
| **Reward Structure** | [tutorial1/egoMouseLook.py:199-236]() | -100 (eaten), +50 (cheese), -1 (default) |
| **Action Space** | [tutorial1/egoMouseLook.py:17]() | 8 directional movements |
| **Q-Table Growth** | [tutorial1/README.md:239-252]() | ~10MB after 1M generations |

Sources: [tutorial1/egoMouseLook.py:117-173](), [tutorial1/README.md:17-50]()

## SARSA Implementation and Comparison

### Algorithm Differences

SARSA (State-Action-Reward-State-Action) differs from Q-learning in its update mechanism:

```mermaid
graph TD
    subgraph "Q-Learning (Off-Policy)"
        QL_UPDATE["Q(s,a) += α(r + γ max Q(s',a') - Q(s,a))"]
        QL_NEXT["Uses max over all actions"]
        QL_POLICY["Can use different behavior policy"]
    end
    
    subgraph "SARSA (On-Policy)"  
        SARSA_UPDATE["Q(s,a) += α(r + γ Q(s',a') - Q(s,a))"]
        SARSA_NEXT["Uses actual next action a'"]
        SARSA_POLICY["Must use same policy for action selection"]
    end
    
    CLIFF_ENV["Cliff Environment"] --> QL_RESULT["Optimal but risky path"]
    CLIFF_ENV --> SARSA_RESULT["Safe suboptimal path"]
```

Sources: [tutorial2/README.md:15-31](), [tutorial2/cliff_Q.py:39-77](), [tutorial2/cliff_S.py:39-77]()

### Comparative Results

The cliff walking environment reveals behavioral differences:

| Algorithm | Score (Generation 99,000) | Cliff Falls | Path Strategy |
|-----------|---------------------------|--------------|---------------|
| **Q-Learning** | 57 | 15 | Quickest path (risky) |
| **SARSA** | 49 | 4 | Safest path (conservative) |

Sources: [tutorial2/README.md:65-72]()

## Deep Q-Networks Implementation

### Architecture Overview

The DQN implementation in Tutorial 5 transitions from tabular to function approximation:

```mermaid
graph TD
    subgraph "DeepQ Class Components"
        DEEPQ_INIT["DeepQ.__init__()"] --> MODEL["self.model"]
        DEEPQ_INIT --> TARGET["self.targetModel"]
        DEEPQ_INIT --> MEM["self.memory"]
        
        MODEL --> CREATE["createModel()"]
        TARGET --> CREATE
        MEM --> MEMORY_CLASS["Memory Class"]
    end
    
    subgraph "Neural Network Architecture"
        INPUT["Input Layer (4 neurons)"] --> HIDDEN1["Hidden Layer 1 (30/300 neurons)"]
        HIDDEN1 --> HIDDEN2["Hidden Layer 2 (30/300 neurons)"]
        HIDDEN2 --> OUTPUT["Output Layer (2 neurons)"]
        ACTIVATION["ReLU Activation"] --> HIDDEN1
        ACTIVATION --> HIDDEN2
        LINEAR["Linear Activation"] --> OUTPUT
    end
    
    subgraph "Training Components"
        EXPERIENCE["Experience Replay"] --> MINIBATCH["getMiniBatch()"]
        TARGET_UPDATE["Target Network Updates"] --> BACKUP["backupNetwork()"]
        QVALUES["Q-Value Prediction"] --> GETQVALUES["getQValues()"]
    end
    
    CREATE --> INPUT
    MEMORY_CLASS --> EXPERIENCE
```

Sources: [tutorial5/dqn-cartpole.py:78-296](), [tutorial5/dqn-cartpole.py:31-77]()

### Key DQN Features

The implementation includes essential DQN components:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Experience Replay** | [tutorial5/dqn-cartpole.py:31-77]() | `Memory` class stores (s,a,r,s') tuples |
| **Target Network** | [tutorial5/dqn-cartpole.py:110-111]() | Separate network for stable targets |
| **ε-Greedy Exploration** | [tutorial5/dqn-cartpole.py:226-232]() | `selectAction()` with exploration rate |
| **Minibatch Learning** | [tutorial5/dqn-cartpole.py:267-295]() | `learnOnMiniBatch()` for efficient training |

Sources: [tutorial5/dqn-cartpole.py:78-370]()

### Training Configuration

Default hyperparameters for DQN training:

```python
epochs = 1000
steps = 100000  
updateTargetNetwork = 10000
explorationRate = 1
minibatch_size = 128
learnStart = 128
learningRate = 0.00025
discountFactor = 0.99
memorySize = 1000000
```

Sources: [tutorial5/dqn-cartpole.py:299-308]()

## Advanced DQN with Baselines Integration

Tutorial 11 demonstrates integration with OpenAI Baselines for production-ready implementations:

```mermaid
graph LR
    subgraph "Baselines Integration"
        TRAIN["train_cartpole_dqn.py"] --> DEEPQ_LEARN["deepq.learn()"]
        MODELS["Multiple Network Architectures"] --> DEEPQ_LEARN
        CALLBACK["Callback Function"] --> DEEPQ_LEARN
        
        ENJOY["enjoy_cartpole_dqn.py"] --> DEEPQ_LOAD["deepq.load()"]
        SAVED_MODEL["cartpole_model_DQN_*.pkl"] --> DEEPQ_LOAD
    end
    
    subgraph "Network Architectures Tested"
        ARCH1["[64]"] --> MODELS
        ARCH2["[128]"] --> MODELS  
        ARCH3["[64,64]"] --> MODELS
        ARCH4["[128,128]"] --> MODELS
        ARCH5["[256,256]"] --> MODELS
    end
```

Sources: [tutorial11/code/train_cartpole_dqn.py:1-44](), [tutorial11/code/enjoy_cartpole_dqn.py:1-15]()

## Value-Based Methods Progression

The repository demonstrates a clear progression in complexity and capability:

```mermaid
graph TD
    subgraph "Complexity Progression"
        BASIC["Tabular Q-Learning"] --> COMPARISON["Algorithm Comparison"]
        COMPARISON --> FUNCTION_APPROX["Function Approximation"]
        FUNCTION_APPROX --> PRODUCTION["Production Implementation"]
    end
    
    subgraph "Environment Progression"
        CELLULAR["Cellular World (Discrete)"] --> CLIFF["Cliff Walking (Grid)"]
        CLIFF --> CARTPOLE["CartPole (Continuous State)"]
        CARTPOLE --> MOUNTAINCAR["MountainCar (Continuous)"]
    end
    
    subgraph "Implementation Features"
        DICT["Dictionary Storage"] --> REPLAY["Experience Replay"]
        REPLAY --> TARGET_NET["Target Networks"]
        TARGET_NET --> BASELINES["Professional Libraries"]
    end
    
    BASIC --> CELLULAR
    COMPARISON --> CLIFF
    FUNCTION_APPROX --> CARTPOLE
    PRODUCTION --> MOUNTAINCAR
```

Sources: [tutorial1/README.md:1-275](), [tutorial2/README.md:1-84](), [tutorial5/README.md:1-81](), [tutorial11/code/train_cartpole_dqn.py:1-44]()

This progression allows learners to understand value-based methods from fundamental concepts through to state-of-the-art implementations, with each tutorial building upon previous knowledge while introducing new complexity and capabilities.

---

# Page: Policy-Based Methods

# Policy-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/code/train_cartpole_pg.py](tutorial11/code/train_cartpole_pg.py)
- [tutorial12/README.md](tutorial12/README.md)
- [tutorial12/README.tex.md](tutorial12/README.tex.md)
- [tutorial12/code/plotting.py](tutorial12/code/plotting.py)
- [tutorial12/code/train_cartpole_pg.py](tutorial12/code/train_cartpole_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg.py](tutorial12/code/train_mountaincar_continuous_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg_baselines.py](tutorial12/code/train_mountaincar_continuous_pg_baselines.py)
- [tutorial12/tex/5adb523f872c74e09aef72f6f60f99d2.svg](tutorial12/tex/5adb523f872c74e09aef72f6f60f99d2.svg)
- [tutorial12/tex/c0295aa23ffaa25a05c433933a82a379.svg](tutorial12/tex/c0295aa23ffaa25a05c433933a82a379.svg)
- [tutorial12/tex/dbaa151e1b14c7296964194eb07b7a5b.svg](tutorial12/tex/dbaa151e1b14c7296964194eb07b7a5b.svg)
- [tutorial15/README.md](tutorial15/README.md)

</details>



This document covers the policy-based reinforcement learning methods implemented in this repository, including REINFORCE, Vanilla Policy Gradient (VPG), and Actor-Critic approaches. These methods directly optimize parameterized policies rather than learning value functions first. For value-based methods like Q-Learning and DQN, see [Value-Based Methods](#2.1). For advanced hybrid approaches, see [Actor-Critic Methods](#2.3).

## Overview

Policy-based methods optimize a parameterized policy `π_θ(a|s)` directly by following gradients of the expected return. Unlike value-based methods, they can handle continuous action spaces naturally and provide convergence guarantees to local optima, making them particularly suitable for robotics applications.

```mermaid
graph TD
    subgraph "Policy-Based Method Types"
        REINFORCE["REINFORCE<br/>Basic Policy Gradient"]
        VPG["Vanilla Policy Gradient<br/>REINFORCE + Baseline"]
        AC["Actor-Critic<br/>Policy + Value Function"]
    end
    
    subgraph "Key Advantages"
        CONT["Continuous Action Spaces"]
        CONV["Local Convergence Guarantees"]
        DOMAIN["Domain Knowledge Integration"]
        SMOOTH["Smooth Policy Updates"]
    end
    
    subgraph "Core Components"
        POLICY["Policy π_θ(a|s)"]
        BASELINE["Baseline b(s)"]
        GRADIENT["Policy Gradient ∇_θ J(θ)"]
    end
    
    REINFORCE --> VPG
    VPG --> AC
    
    REINFORCE --> POLICY
    VPG --> POLICY
    VPG --> BASELINE
    AC --> POLICY
    AC --> BASELINE
    
    POLICY --> CONT
    POLICY --> CONV
    BASELINE --> SMOOTH
```

**Sources:** [tutorial12/README.tex.md:1-10]()

## REINFORCE Algorithm

REINFORCE uses the likelihood ratio trick to estimate policy gradients without requiring environment model knowledge. The algorithm samples trajectories and uses the return to weight the log-probability gradient.

### Mathematical Foundation

The policy gradient is estimated using:
- **Gradient Estimator**: `g_RF = ⟨(Σ∇_θ log π_θ(a_k|s_k))(Σγr_l - b)⟩`
- **Likelihood Ratio**: `∇_θ p_θ(τ) = p_θ(τ) ∇_θ log p_θ(τ)`
- **Sample-based Estimation**: Expectation replaced by sample averages over trajectories

```mermaid
graph LR
    subgraph "REINFORCE Process"
        SAMPLE["Sample Trajectories<br/>τ ~ π_θ"]
        RETURN["Compute Returns<br/>R_t = Σγ^(t'-t)r_t'"]
        GRAD["Compute Gradient<br/>∇_θ log π_θ(a_t|s_t)"]
        WEIGHT["Weight by Return<br/>∇_θ log π_θ(a_t|s_t) × R_t"]
        UPDATE["Update Policy<br/>θ ← θ + α∇_θJ"]
    end
    
    SAMPLE --> RETURN
    RETURN --> GRAD
    GRAD --> WEIGHT
    WEIGHT --> UPDATE
    UPDATE --> SAMPLE
```

**Sources:** [tutorial12/README.tex.md:44-124]()

## Vanilla Policy Gradient Implementation

The VPG implementation extends REINFORCE by adding a baseline to reduce variance while maintaining unbiased gradient estimates.

### Core Components

```mermaid
graph TD
    subgraph "VPG Architecture"
        POLICY_NET["PolicyEstimator<br/>Neural Network π_θ"]
        VALUE_NET["ValueEstimator<br/>Baseline Network b_φ"]
        TRAINER["Training Loop<br/>actor_critic()"]
    end
    
    subgraph "Policy Network Structure"
        INPUT_P["State Input<br/>tf.placeholder"]
        HIDDEN_P["Hidden Layers<br/>fully_connected"]
        OUTPUT_P["Action Distribution<br/>Normal/Softmax"]
    end
    
    subgraph "Value Network Structure"
        INPUT_V["State Input<br/>tf.placeholder"]
        HIDDEN_V["Hidden Layers<br/>fully_connected"]
        OUTPUT_V["State Value<br/>Linear Output"]
    end
    
    POLICY_NET --> INPUT_P
    INPUT_P --> HIDDEN_P
    HIDDEN_P --> OUTPUT_P
    
    VALUE_NET --> INPUT_V
    INPUT_V --> HIDDEN_V
    HIDDEN_V --> OUTPUT_V
    
    TRAINER --> POLICY_NET
    TRAINER --> VALUE_NET
```

**Sources:** [tutorial12/code/train_mountaincar_continuous_pg.py:67-152]()

### Key Classes and Functions

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `PolicyEstimator` | [tutorial12/code/train_mountaincar_continuous_pg.py:67-117]() | Parameterized policy with continuous actions |
| `ValueEstimator` | [tutorial12/code/train_mountaincar_continuous_pg.py:118-152]() | Baseline value function |
| `policy_gradient()` | [tutorial12/code/train_cartpole_pg.py:61-96]() | Discrete action policy network |
| `value_gradient()` | [tutorial12/code/train_cartpole_pg.py:98-129]() | Value network for baseline |
| `actor_critic()` | [tutorial12/code/train_mountaincar_continuous_pg.py:154-211]() | Main training algorithm |

**Sources:** [tutorial12/code/train_mountaincar_continuous_pg.py:1-367](), [tutorial12/code/train_cartpole_pg.py:1-259]()

## Training Process

The VPG training follows a specific algorithm that collects trajectories, computes advantages, and updates both policy and value networks.

```mermaid
graph TD
    subgraph "Training Algorithm"
        INIT["Initialize θ, φ<br/>policy_estimator, value_estimator"]
        COLLECT["Collect Trajectories<br/>run_episode()"]
        RETURNS["Compute Returns<br/>R_t = Σγ^(t'-t)r_t'"]
        ADVANTAGE["Compute Advantages<br/>A_t = R_t - b_φ(s_t)"]
        UPDATE_V["Update Value Function<br/>minimize ||b_φ(s_t) - R_t||²"]
        UPDATE_P["Update Policy<br/>maximize Σlog π_θ(a_t|s_t)A_t"]
    end
    
    INIT --> COLLECT
    COLLECT --> RETURNS
    RETURNS --> ADVANTAGE
    ADVANTAGE --> UPDATE_V
    UPDATE_V --> UPDATE_P
    UPDATE_P --> COLLECT
    
    subgraph "Code Implementation"
        RUN_EPISODE["run_episode()<br/>Trajectory Collection"]
        FEED_DICT["TensorFlow feed_dict<br/>State/Action/Advantage"]
        OPTIMIZER["AdamOptimizer<br/>Policy & Value Updates"]
    end
    
    COLLECT -.-> RUN_EPISODE
    UPDATE_V -.-> FEED_DICT
    UPDATE_P -.-> OPTIMIZER
```

**Sources:** [tutorial11/code/train_cartpole_pg.py:131-234](), [tutorial12/code/train_cartpole_pg.py:125-150]()

## Implementation Details

### Discrete Action Spaces

For discrete environments like CartPole, the policy uses softmax output:

```mermaid
graph LR
    subgraph "Discrete Policy Network"
        STATE["State s<br/>[None,4]"]
        PARAMS["Linear Transform<br/>tf.matmul(state,params)"]
        SOFTMAX["Softmax Distribution<br/>tf.nn.softmax"]
        ACTION["Sample Action<br/>random.uniform"]
    end
    
    STATE --> PARAMS
    PARAMS --> SOFTMAX
    SOFTMAX --> ACTION
    
    subgraph "Loss Computation"
        LOG_PROB["Log Probability<br/>tf.log(good_probabilities)"]
        ELIGIBILITY["Eligibility<br/>log_prob × advantages"]
        LOSS["Policy Loss<br/>-tf.reduce_sum(eligibility)"]
    end
    
    ACTION --> LOG_PROB
    LOG_PROB --> ELIGIBILITY
    ELIGIBILITY --> LOSS
```

**Sources:** [tutorial12/code/train_cartpole_pg.py:84-96]()

### Continuous Action Spaces

For continuous control, the policy outputs parameters of a normal distribution:

```mermaid
graph LR
    subgraph "Continuous Policy Network"
        STATE_C["Featurized State<br/>RBF Features [400]"]
        MU["Mean μ<br/>fully_connected"]
        SIGMA["Std σ<br/>fully_connected + softplus"]
        NORMAL["Normal Distribution<br/>tf.contrib.distributions.Normal"]
        SAMPLE["Sample Action<br/>normal_dist._sample_n(1)"]
        CLIP["Clip to Bounds<br/>tf.clip_by_value"]
    end
    
    STATE_C --> MU
    STATE_C --> SIGMA
    MU --> NORMAL
    SIGMA --> NORMAL
    NORMAL --> SAMPLE
    SAMPLE --> CLIP
```

**Sources:** [tutorial12/code/train_mountaincar_continuous_pg.py:74-95]()

## Stochastic vs Deterministic Policies

Policy-based methods can use either stochastic or deterministic policies, each with different characteristics:

| Aspect | Stochastic Policy | Deterministic Policy |
|--------|------------------|---------------------|
| **Action Selection** | `a ~ π_θ(a\|s)` | `a = π_θ(s)` |
| **Gradient Integration** | Over state and action spaces | Over state space only |
| **Sample Efficiency** | Lower (more samples needed) | Higher |
| **Exploration** | Built-in through randomness | Requires separate mechanism |
| **Implementation** | Most VPG implementations | Advanced methods (DDPG) |

**Sources:** [tutorial12/README.tex.md:152-160]()

## Common Implementation Issues

The repository identifies several challenges with basic VPG implementations:

### Network Architecture Problems

Simple linear networks often perform poorly compared to deeper architectures used in advanced methods:

```mermaid
graph TD
    subgraph "Basic VPG Issues"
        LINEAR["Linear Classifiers<br/>activation_fn=None"]
        POOR["Poor Performance<br/>Unstable Learning"]
        FORGET["Catastrophic Forgetting<br/>Loss of Prior Learning"]
    end
    
    subgraph "Advanced Method Architecture"
        HIDDEN["2 Hidden Layers<br/>64 neurons each"]
        ACTIVATION["Non-linear Activation<br/>tf.nn.tanh/relu"]
        STABLE["Stable Performance<br/>Better Convergence"]
    end
    
    LINEAR --> POOR
    POOR --> FORGET
    
    HIDDEN --> ACTIVATION
    ACTIVATION --> STABLE
```

**Sources:** [tutorial15/README.md:14-74]()

### Training Instability

VPG methods can suffer from high variance and unstable learning, particularly with basic implementations that lack proper baseline estimation or use inadequate network architectures.

**Sources:** [tutorial15/README.md:1-10](), [tutorial15/README.md:101-104]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/README.md](tutorial11/README.md)
- [tutorial11/README.tex.md](tutorial11/README.tex.md)
- [tutorial11/code/cross_entropy_method.py](tutorial11/code/cross_entropy_method.py)
- [tutorial11/code/enjoy_mountaincar_dqn.py](tutorial11/code/enjoy_mountaincar_dqn.py)
- [tutorial11/trial.tex.md](tutorial11/trial.tex.md)
- [tutorial9/README.md](tutorial9/README.md)
- [tutorial9/ddpg.py](tutorial9/ddpg.py)
- [tutorial9/ddpg_notebook.ipynb](tutorial9/ddpg_notebook.ipynb)
- [tutorial9/pg-pong.py](tutorial9/pg-pong.py)
- [tutorial9/replay_buffer.py](tutorial9/replay_buffer.py)
- [tutorial9/replay_buffer.pyc](tutorial9/replay_buffer.pyc)
- [tutorial9/tensorboard-vis1.png](tutorial9/tensorboard-vis1.png)
- [tutorial9/tensorboard-vis2.png](tutorial9/tensorboard-vis2.png)

</details>



This document covers the implementation and theory of actor-critic reinforcement learning algorithms in the basic reinforcement learning repository. Actor-critic methods combine value-based and policy-based approaches by maintaining both a policy function (actor) and a value function (critic) that work together during training.

For pure policy-based methods like REINFORCE and vanilla policy gradients, see [Policy-Based Methods](#2.2). For value-only approaches like Q-Learning and DQN, see [Value-Based Methods](#2.1).

## Core Actor-Critic Architecture

Actor-critic algorithms maintain two separate neural networks that collaborate during training. The actor network learns a policy that maps states to actions, while the critic network learns to evaluate state-action pairs or states to provide feedback to the actor.

```mermaid
graph TB
    subgraph "Actor-Critic Framework"
        State["State s"] 
        Actor["Actor Network π(s|θ)"]
        Action["Action a"]
        Critic["Critic Network Q(s,a|φ) or V(s|φ)"]
        Environment["Environment"]
        Reward["Reward r"]
        NextState["Next State s'"]
    end
    
    State --> Actor
    State --> Critic
    Actor --> Action
    Action --> Environment
    State --> Environment
    Environment --> Reward
    Environment --> NextState
    
    subgraph "Training Updates"
        PolicyGrad["Policy Gradient ∇θJ(θ)"]
        ValueUpdate["Value Function Update"]
        Advantage["Advantage A(s,a)"]
    end
    
    Critic --> Advantage
    Advantage --> PolicyGrad
    Reward --> ValueUpdate
    NextState --> ValueUpdate
    
    PolicyGrad --> Actor
    ValueUpdate --> Critic
```

Sources: [tutorial11/README.tex.md:171-211](), [tutorial9/ddpg_notebook.ipynb:28-34]()

## DDPG Implementation Architecture

Deep Deterministic Policy Gradients (DDPG) is a specific actor-critic algorithm designed for continuous action spaces. The implementation in this repository demonstrates the core components and their interactions.

```mermaid
graph TB
    subgraph "DDPG Core Classes"
        ActorNet["ActorNetwork"]
        CriticNet["CriticNetwork"] 
        ReplayBuf["ReplayBuffer"]
        Training["train()"]
    end
    
    subgraph "ActorNetwork Methods"
        CreateActor["create_actor_network()"]
        ActorTrain["train()"]
        ActorPredict["predict()"]
        ActorTarget["predict_target()"]
        UpdateActor["update_target_network()"]
    end
    
    subgraph "CriticNetwork Methods"
        CreateCritic["create_critic_network()"]
        CriticTrain["train()"]
        CriticPredict["predict()"]
        CriticTarget["predict_target()"] 
        ActionGrads["action_gradients()"]
        UpdateCritic["update_target_network()"]
    end
    
    subgraph "Training Components"
        ExperienceReplay["Experience Replay"]
        TargetNetworks["Target Networks"]
        NoiseExploration["Exploration Noise"]
    end
    
    ActorNet --> CreateActor
    ActorNet --> ActorTrain
    ActorNet --> ActorPredict
    ActorNet --> ActorTarget
    ActorNet --> UpdateActor
    
    CriticNet --> CreateCritic
    CriticNet --> CriticTrain
    CriticNet --> CriticPredict
    CriticNet --> CriticTarget
    CriticNet --> ActionGrads
    CriticNet --> UpdateCritic
    
    Training --> ReplayBuf
    Training --> ExperienceReplay
    Training --> TargetNetworks
    Training --> NoiseExploration
```

Sources: [tutorial9/ddpg.py:59-141](), [tutorial9/ddpg.py:143-233](), [tutorial9/ddpg_notebook.ipynb:178-262]()

## DDPG Network Architectures

The DDPG implementation uses specific neural network architectures for both actor and critic networks, with careful initialization and scaling.

### Actor Network Structure

| Layer | Input Dimension | Output Dimension | Activation | Purpose |
|-------|----------------|------------------|------------|---------|
| Input | `state_dim` | 400 | ReLU | State representation |
| Hidden | 400 | 300 | ReLU | Feature extraction |
| Output | 300 | `action_dim` | tanh | Action output |
| Scaling | `action_dim` | `action_dim` | Linear | Scale to action bounds |

### Critic Network Structure  

| Layer | Input Dimension | Output Dimension | Activation | Purpose |
|-------|----------------|------------------|------------|---------|
| State Input | `state_dim` | 400 | ReLU | State processing |
| Action Input | `action_dim` | 300 | None | Action processing |
| Combined | 400 + 300 | 300 | ReLU | State-action fusion |
| Output | 300 | 1 | Linear | Q-value estimation |

Sources: [tutorial9/ddpg.py:108-118](), [tutorial9/ddpg.py:188-204](), [tutorial9/ddpg_notebook.ipynb:229-239]()

## Training Process Flow

The DDPG training process implements the core actor-critic learning algorithm with experience replay and target networks for stability.

```mermaid
graph TD
    Start["Training Start"] --> InitReplay["Initialize ReplayBuffer"]
    InitReplay --> InitTargets["Initialize Target Networks"]
    InitTargets --> Episode["Start Episode"]
    
    Episode --> GetState["Get Current State s"]
    GetState --> ActorAction["Actor: a = π(s) + noise"]
    ActorAction --> EnvStep["Environment: s', r, done = step(a)"]
    EnvStep --> StoreExp["Store (s,a,r,s') in ReplayBuffer"]
    
    StoreExp --> CheckBatch["ReplayBuffer.size() > MINIBATCH_SIZE?"]
    CheckBatch -->|No| UpdateState["s = s'"]
    CheckBatch -->|Yes| SampleBatch["Sample batch from ReplayBuffer"]
    
    SampleBatch --> CalcTargets["Calculate target Q-values"]
    CalcTargets --> TrainCritic["Train CriticNetwork"]
    TrainCritic --> GetGrads["Get action gradients from Critic"]
    GetGrads --> TrainActor["Train ActorNetwork with gradients"]
    TrainActor --> UpdateTargets["Update target networks"]
    UpdateTargets --> UpdateState
    
    UpdateState --> CheckDone["Episode done?"]
    CheckDone -->|No| GetState
    CheckDone -->|Yes| Episode
```

Sources: [tutorial9/ddpg.py:256-340](), [tutorial9/ddpg_notebook.ipynb:397-481]()

## Key Implementation Details

### Experience Replay Buffer

The `ReplayBuffer` class stores transitions and provides random sampling for training stability:

```mermaid
graph LR
    subgraph "ReplayBuffer Class"
        Init["__init__(buffer_size, random_seed)"]
        Add["add(s, a, r, t, s2)"]
        Sample["sample_batch(batch_size)"]
        Size["size()"]
        Clear["clear()"]
    end
    
    subgraph "Data Structure"
        Deque["collections.deque()"]
        Count["self.count"]
        BufferSize["self.buffer_size"]
    end
    
    Init --> Deque
    Init --> Count  
    Init --> BufferSize
    Add --> Deque
    Sample --> Deque
    Size --> Count
    Clear --> Deque
```

Sources: [tutorial9/replay_buffer.py:10-51](), [tutorial9/ddpg_notebook.ipynb:111-152]()

### Target Network Updates

Both actor and critic maintain target networks that are slowly updated for training stability:

- **Soft Update Formula**: `target_params = τ * online_params + (1-τ) * target_params`
- **Update Frequency**: Every training step
- **Tau Value**: 0.001 (very slow updates)

The target networks are used for computing stable Q-value targets during critic training.

Sources: [tutorial9/ddpg.py:89-92](), [tutorial9/ddpg.py:169-171]()

## Training Parameters and Hyperparameters

The DDPG implementation uses specific hyperparameters that are crucial for stable training:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ACTOR_LEARNING_RATE` | 0.0001 | Actor network learning rate |
| `CRITIC_LEARNING_RATE` | 0.001 | Critic network learning rate |
| `GAMMA` | 0.99 | Discount factor |
| `TAU` | 0.001 | Target network update rate |
| `BUFFER_SIZE` | 10000 | Experience replay buffer size |
| `MINIBATCH_SIZE` | 64 | Training batch size |

### Exploration Strategy

DDPG uses additive noise for exploration in continuous action spaces:
- **Noise Type**: Decaying exploration noise
- **Formula**: `action = actor(state) + (1.0 / (1.0 + episode))`
- **Decay**: Inversely proportional to episode number

Sources: [tutorial9/ddpg.py:22-52](), [tutorial9/ddpg.py:284]()

## Connection to Policy Gradient Theory

Actor-critic methods bridge policy gradients and value function approximation. The repository includes theoretical coverage in Tutorial 11:

### Vanilla Policy Gradient Algorithm
The baseline algorithm that actor-critic extends:

1. **Initialize** policy parameters θ and baseline b
2. **For each iteration**:
   - Collect trajectories using current policy
   - Compute returns `R_t = Σ γ^(t'-t) r_t'`
   - Compute advantage estimates `A_t = R_t - b(s_t)`
   - Update policy using gradient `∇_θ log π(a_t|s_t,θ) A_t`

### Actor-Critic Enhancement
Actor-critic replaces the baseline with a learned value function, providing:
- **Lower variance** gradient estimates
- **Online learning** without episode completion
- **Better sample efficiency** through value function bootstrapping

Sources: [tutorial11/README.tex.md:179-204](), [tutorial11/README.tex.md:243-274]()

---

# Page: Advanced Methods

# Advanced Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tutorial10/README.md](tutorial10/README.md)
- [tutorial10/gps/gui/gps_training_gui.py](tutorial10/gps/gui/gps_training_gui.py)
- [tutorial10/gps_illustration.png](tutorial10/gps_illustration.png)
- [tutorial10/gps_notebook.ipynb](tutorial10/gps_notebook.ipynb)
- [tutorial10/gps_notebook_box2d_arm_example.ipynb](tutorial10/gps_notebook_box2d_arm_example.ipynb)
- [tutorial10/gps_pb2.py](tutorial10/gps_pb2.py)
- [tutorial10/gps_testenv.png](tutorial10/gps_testenv.png)
- [tutorial10/trajectory_optimization.png](tutorial10/trajectory_optimization.png)
- [tutorial11/README.md](tutorial11/README.md)
- [tutorial11/README.tex.md](tutorial11/README.tex.md)
- [tutorial11/code/cross_entropy_method.py](tutorial11/code/cross_entropy_method.py)
- [tutorial11/code/enjoy_mountaincar_dqn.py](tutorial11/code/enjoy_mountaincar_dqn.py)
- [tutorial11/trial.tex.md](tutorial11/trial.tex.md)

</details>



This document covers sophisticated reinforcement learning techniques that go beyond basic value-based and policy-based methods. These include methods that transform the RL problem structure, leverage advanced mathematical frameworks, or incorporate cutting-edge research approaches for improved sample efficiency and performance.

For basic RL algorithms, see [Core Algorithms](#2). For standard policy methods, see [Policy-Based Methods](#2.2) and [Actor-Critic Methods](#2.3).

## Guided Policy Search

Guided Policy Search (GPS) represents a paradigm shift that transforms the reinforcement learning problem into supervised learning by using trajectory-centric algorithms to generate training data for neural network policies.

### GPS Algorithm Overview

The GPS algorithm optimizes linear-Gaussian controllers `p_i(u_t | x_t)` that induce trajectory distributions `p_i(τ)`. Each controller succeeds from different initial states, helping generalize across the state distribution. The final policy `π_θ(u_t | o_t)` learns from observations only, without requiring known dynamics.

```mermaid
graph TD
    subgraph "GPS Training Loop"
        A["Linear-Gaussian Controllers p_i(u_t|x_t)"] --> B["Sample Trajectories τ_i^j"]
        B --> C["Fit Dynamics p_i(x_{t+1}|x_t,u_t)"]
        C --> D["Update Controllers"]
        B --> E["Train Policy π_θ(u_t|o_t)"]
        E --> F["Policy Evaluation"]
        F --> A
        D --> A
    end
    
    subgraph "Data Flow"
        G["Physical System"] --> H["Trajectory Samples"]
        H --> I["Supervised Learning Dataset"]
        I --> J["Neural Network Policy"]
    end
```

Sources: [tutorial10/gps_notebook.ipynb:40-50]()

### Core GPS Implementation Classes

The GPS implementation centers around several key classes that handle trajectory representation, dynamics modeling, and training coordination.

```mermaid
graph LR
    subgraph "Trajectory Management"
        Sample["Sample"] --> SampleList["SampleList"]
        Sample --> |"stores sensor data"| TrajectoryData["trajectory data"]
    end
    
    subgraph "Dynamics Learning"
        Dynamics["Dynamics"] --> DynamicsPriorGMM["DynamicsPriorGMM"]
        DynamicsPriorGMM --> GMM["GMM"]
        GMM --> |"fits clusters"| GaussianMixture["Gaussian mixture"]
    end
    
    subgraph "Training Infrastructure"
        GPSTrainingGUI["GPSTrainingGUI"] --> ActionPanel["ActionPanel"]
        GPSTrainingGUI --> Plotter3D["Plotter3D"]
        GPSTrainingGUI --> MeanPlotter["MeanPlotter"]
    end
    
    Sample --> |"provides data to"| DynamicsPriorGMM
```

The `Sample` class in [tutorial10/gps_notebook.ipynb:162-258]() handles individual trajectory storage with methods like `get_X()`, `get_U()`, and `get_obs()` for retrieving states, actions, and observations respectively.

Sources: [tutorial10/gps_notebook.ipynb:162-258](), [tutorial10/gps/gui/gps_training_gui.py:38-425]()

### Dynamics Prior with Gaussian Mixture Models

GPS uses a sophisticated dynamics prior based on Gaussian Mixture Models to reduce sample complexity. The `DynamicsPriorGMM` class implements this approach:

```mermaid
graph TD
    subgraph "GMM Dynamics Prior"
        A["Transition Data [x_t, u_t, x_{t+1}]"] --> B["GMM.fit()"]
        B --> C["Cluster Assignment"]
        C --> D["E-step: Compute Probabilities"]
        D --> E["M-step: Update Parameters"]
        E --> F["Converged Clusters"]
        F --> G["Prior Parameters μ₀, Φ, m, n₀"]
    end
    
    subgraph "Prior Inference"
        H["New Transition Points"] --> I["GMM.inference()"]
        I --> J["Posterior Weights"]
        J --> K["Dynamics Parameters"]
    end
```

The `gauss_fit_joint_prior()` function in [tutorial10/gps_notebook.ipynb:119-141]() performs Gaussian fitting with the GMM prior, computing dynamics parameters `fd`, `fc`, and `dynsig` for the linear dynamics model.

Sources: [tutorial10/gps_notebook.ipynb:654-726](), [tutorial10/gps_notebook.ipynb:418-608]()

## Distributional Reinforcement Learning

Distributional RL extends traditional value functions from expectations to full return distributions, providing richer information about uncertainty and risk.

### C51 Algorithm Implementation

The C51 algorithm represents return distributions using categorical distributions over fixed support points. Instead of learning `Q(s,a) = E[R]`, it learns the full distribution `Z(s,a)`.

```mermaid
graph LR
    subgraph "Traditional RL"
        A["Q(s,a) = E[R]"] --> B["Single Value"]
    end
    
    subgraph "Distributional RL"
        C["Z(s,a)"] --> D["51-way Softmax"]
        D --> E["Categorical Distribution"]
        E --> F["Support [-10, 10]"]
    end
    
    subgraph "Bellman Update"
        G["Categorical Bellman Operator"] --> H["Project onto Support"]
        H --> I["Minimize Cross-Entropy Loss"]
    end
```

The distributional Bellman equation becomes: `Z(s,a) = R(s,a,S') + γZ(S',A')` where capital letters represent random variables.

Sources: [tutorial11/README.tex.md:385-420]()

### Benefits of Distributional RL

Distributional RL provides significant improvements in data efficiency and performance. The C51 implementation shows approximately 700% improvement over standard DQN on Atari benchmarks, demonstrating the value of modeling uncertainty explicitly.

Sources: [tutorial11/README.tex.md:416-420]()

## Model-Based Methods

Model-based RL learns environment dynamics to improve sample efficiency, particularly valuable for expensive simulators or real-world robotics applications.

### Model Learning Framework

```mermaid
graph TD
    subgraph "Model Learning"
        A["Experience (s,a,r,s')"] --> B["Dynamics Model f(s,a)"]
        B --> C["Reward Model r(s,a)"]
        C --> D["Planning Algorithm"]
    end
    
    subgraph "Planning Integration"
        D --> E["Model Predictive Control"]
        D --> F["Monte Carlo Tree Search"]
        D --> G["Trajectory Optimization"]
    end
    
    subgraph "Policy Learning"
        E --> H["Policy Update"]
        F --> H
        G --> H
        H --> I["Improved Policy π"]
    end
```

Model-based methods are particularly important for robotics applications where sample efficiency is critical due to hardware constraints and safety considerations.

Sources: [tutorial11/README.tex.md:422-424]()

## Advanced Exploration Methods

### Neural Episodic Control

Neural Episodic Control (NEC) combines parametric and non-parametric approaches for improved exploration and learning.

```mermaid
graph LR
    subgraph "NEC Architecture"
        A["Neural Network"] --> B["Parametric Component"]
        C["Episodic Memory"] --> D["Non-parametric Component"]
        B --> E["Combined Value Estimate"]
        D --> E
    end
    
    subgraph "Memory Management"
        F["Experience Buffer"] --> G["Key-Value Pairs"]
        G --> H["Nearest Neighbor Lookup"]
        H --> I["Memory-based Values"]
    end
```

NEC demonstrates strong performance by leveraging both learned representations and explicit memory mechanisms.

Sources: [tutorial11/README.tex.md:425-426]()

### Cross-Entropy Method

The repository includes a cross-entropy method implementation for derivative-free optimization, providing an alternative to gradient-based policy search.

```mermaid
graph TD
    subgraph "Cross-Entropy Method"
        A["Initialize Distribution θ ~ N(μ,σ)"] --> B["Sample N Policies"]
        B --> C["Evaluate Policies"]
        C --> D["Select Top p Performers"]
        D --> E["Update μ,σ from Elite Set"]
        E --> F["Add Exploration Noise"]
        F --> A
    end
```

The implementation in [tutorial11/code/cross_entropy_method.py:30-73]() demonstrates parameter evolution for CartPole control with noise scheduling and elite selection.

Sources: [tutorial11/code/cross_entropy_method.py:1-73]()

## Hierarchical Reinforcement Learning

Hierarchical RL captures structure in policy space through temporal abstractions and sub-goal decomposition.

### HRL Framework Concepts

```mermaid
graph TD
    subgraph "Hierarchical Policy Structure"
        A["Meta-Policy"] --> B["Sub-Policy 1"]
        A --> C["Sub-Policy 2"]
        A --> D["Sub-Policy N"]
    end
    
    subgraph "Temporal Abstraction"
        E["High-level Goals"] --> F["Sub-goal 1"]
        F --> G["Primitive Actions"]
        E --> H["Sub-goal 2"]
        H --> I["Primitive Actions"]
    end
    
    subgraph "Learning Hierarchy"
        J["Option Discovery"] --> K["Feudal Networks"]
        K --> L["Goal-Conditioned Policies"]
    end
```

While HRL shows intuitive appeal for complex task decomposition, the tutorial notes it hasn't yet achieved massive breakthroughs compared to flat policy approaches.

Sources: [tutorial11/README.tex.md:428-431]()

## GPS Training Infrastructure

The GPS implementation includes comprehensive training infrastructure with real-time visualization and control capabilities.

### Training GUI Architecture

```mermaid
graph TD
    subgraph "GPS Training Interface"
        A["GPSTrainingGUI"] --> B["ActionPanel"]
        A --> C["Textbox Components"]
        A --> D["MeanPlotter"]
        A --> E["Plotter3D"]
        A --> F["ImageVisualizer"]
    end
    
    subgraph "Control Flow"
        G["Training Loop"] --> H["Sample Collection"]
        H --> I["GUI Update"]
        I --> J["Trajectory Visualization"]
        J --> K["Cost Plotting"]
    end
    
    subgraph "User Interaction"
        L["Stop/Reset/Go/Fail"] --> M["Mode Management"]
        M --> N["Training Control"]
    end
```

The `GPSTrainingGUI` class in [tutorial10/gps/gui/gps_training_gui.py:38-155]() provides comprehensive monitoring with action panels, cost plotting, 3D trajectory visualization, and algorithm output display.

Sources: [tutorial10/gps/gui/gps_training_gui.py:38-425]()

### Real-World Integration

GPS demonstrates particular strength in robotics applications, with implementations supporting both simulation and real robot deployment through ROS integration.

```mermaid
graph LR
    subgraph "Deployment Pipeline"
        A["Simulation Training"] --> B["Domain Randomization"]
        B --> C["Transfer Learning"]
        C --> D["Real Robot"]
    end
    
    subgraph "ROS Integration"
        E["Gazebo Simulator"] --> F["ROS Topics"]
        F --> G["Robot Hardware"]
        G --> H["Sensor Feedback"]
    end
```

The framework supports multi-robot training and hardware transfer, as discussed in the frontier lectures covering self-supervised learning and sim-to-real transfer.

Sources: [tutorial11/README.tex.md:433-490]()

---

# Page: Tutorials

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

# Page: Basic Tutorials

# Basic Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/rl_qlearning_1.gif](img/rl_qlearning_1.gif)
- [img/rl_qlearning_2.gif](img/rl_qlearning_2.gif)
- [img/rl_sarsa_q.gif](img/rl_sarsa_q.gif)
- [img/rl_sarsa_s.gif](img/rl_sarsa_s.gif)
- [tutorial1/README.md](tutorial1/README.md)
- [tutorial1/cellular.py](tutorial1/cellular.py)
- [tutorial1/egoMouseLook.py](tutorial1/egoMouseLook.py)
- [tutorial1/qlearn.py](tutorial1/qlearn.py)
- [tutorial1/qlearn_mod_random.py](tutorial1/qlearn_mod_random.py)
- [tutorial2/README.md](tutorial2/README.md)
- [tutorial2/cliff_Q.py](tutorial2/cliff_Q.py)
- [tutorial2/cliff_S.py](tutorial2/cliff_S.py)
- [tutorial2/sarsa.pyc](tutorial2/sarsa.pyc)
- [worlds/barrier2.txt](worlds/barrier2.txt)
- [worlds/cliff.txt](worlds/cliff.txt)
- [worlds/cliffs.txt](worlds/cliffs.txt)
- [worlds/grid.txt](worlds/grid.txt)
- [worlds/waco.txt](worlds/waco.txt)

</details>



This section provides an introduction to reinforcement learning through simple tabular methods implemented in discrete cellular world simulations. The basic tutorials focus on fundamental algorithms like Q-learning and SARSA, using straightforward grid-world environments that make learning concepts easy to visualize and understand.

For deep learning-based RL methods, see [Deep Learning Tutorials](#3.2). For policy gradient approaches, see [Policy Methods Tutorials](#3.3). For advanced techniques and robotics integration, see [Advanced Tutorials](#3.4).

## Tutorial Overview and Learning Path

The basic tutorials follow a progressive learning structure designed to build foundational understanding:

```mermaid
graph TD
    START["Getting Started"] --> T1["Tutorial 1: Q-Learning"]
    T1 --> T2["Tutorial 2: SARSA vs Q-Learning"]
    T2 --> NEXT["Advanced Topics"]
    
    T1 --> T1A["Cat-Mouse-Cheese World"]
    T1 --> T1B["QLearn Class"]
    T1 --> T1C["Cellular Framework"]
    
    T2 --> T2A["Cliff World Environment"]
    T2 --> T2B["Sarsa Class"]
    T2 --> T2C["Algorithm Comparison"]
    
    T1A --> ENV1["worlds/waco.txt"]
    T2A --> ENV2["worlds/cliff.txt"]
    
    T1B --> IMPL1["tutorial1/qlearn.py"]
    T2B --> IMPL2["tutorial2/sarsa.py"]
    
    T1C --> FRAME["tutorial1/cellular.py"]
    
    NEXT --> DQN["Deep Q-Networks"]
    NEXT --> PG["Policy Gradients"]
```

Sources: [tutorial1/README.md:1-25](), [tutorial2/README.md:1-11]()

## Tutorial 1: Q-Learning in Cellular Worlds

Tutorial 1 introduces Q-learning through a cat-mouse-cheese simulation where an intelligent mouse learns to collect cheese while avoiding a pursuing cat.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Main Simulation"
        MAIN["egoMouseLook.py"] --> MOUSE["Mouse Agent"]
        MAIN --> CAT["Cat Agent"] 
        MAIN --> CHEESE["Cheese Agent"]
        MAIN --> WORLD["World Instance"]
    end
    
    subgraph "Learning Engine"
        MOUSE --> QLEARN["QLearn Class"]
        QLEARN --> QTABLE["Q-Table Dictionary"]
        QLEARN --> ACTIONS["Action Selection"]
        QLEARN --> UPDATE["Q-Value Updates"]
    end
    
    subgraph "Environment Framework"
        WORLD --> CELLULAR["cellular.World"]
        CELLULAR --> CELL["Cell Objects"]
        CELLULAR --> AGENT["Agent Base Class"]
        CELLULAR --> DISPLAY["Display System"]
    end
    
    subgraph "World Definition"
        WORLD --> WORLDFILE["worlds/waco.txt"]
        WORLDFILE --> WALLS["Wall Patterns"]
        WORLDFILE --> SPACES["Open Spaces"]
    end
    
    MOUSE -.-> AGENT
    CAT -.-> AGENT
    CHEESE -.-> AGENT
```

Sources: [tutorial1/egoMouseLook.py:1-173](), [tutorial1/cellular.py:94-264](), [tutorial1/qlearn.py:1-104]()

### The Cat-Mouse-Cheese Environment

The simulation uses a discrete 2D grid world loaded from a text file format:

| Component | Role | Implementation |
|-----------|------|----------------|
| **Mouse** | Learning agent using Q-learning | `Mouse` class in [tutorial1/egoMouseLook.py:71-130]() |
| **Cat** | Adversarial agent pursuing mouse | `Cat` class in [tutorial1/egoMouseLook.py:51-62]() |
| **Cheese** | Reward target for mouse | `Cheese` class in [tutorial1/egoMouseLook.py:64-69]() |
| **World** | Grid environment with walls | `cellular.World` in [tutorial1/cellular.py:94-264]() |

The mouse observes its surrounding cells within a `lookdist` radius of 2 cells and receives different rewards:
- `-100`: Caught by cat
- `+50`: Collected cheese  
- `-1`: Default step penalty

Sources: [tutorial1/README.md:55-115](), [tutorial1/egoMouseLook.py:17-33]()

### Q-Learning Implementation

The core Q-learning algorithm is implemented in the `QLearn` class with key methods:

```mermaid
graph LR
    subgraph "QLearn Class Structure"
        INIT["__init__()"] --> PARAMS["epsilon, alpha, gamma, actions"]
        GETQ["getQ()"] --> QTABLE["Q-table lookup"]
        LEARNQ["learnQ()"] --> UPDATE["Q-value update rule"]
        CHOOSE["chooseAction()"] --> POLICY["Epsilon-greedy policy"]
        LEARN["learn()"] --> MAXQ["Max Q-value calculation"]
    end
    
    subgraph "Learning Cycle"
        STATE1["state1"] --> ACTION1["action1"]
        ACTION1 --> REWARD["reward"]
        REWARD --> STATE2["state2"]
        STATE2 --> MAXQ
        MAXQ --> UPDATE
    end
```

The Q-learning update rule is implemented in [tutorial1/qlearn.py:86-92]():
```
Q(s,a) += alpha * (reward + gamma * max(Q(s')) - Q(s,a))
```

**Key Parameters:**
- `epsilon=0.1`: Exploration rate for epsilon-greedy action selection
- `alpha=0.1`: Learning rate controlling update magnitude  
- `gamma=0.9`: Discount factor for future rewards
- `actions=range(8)`: Eight directional movements in grid world

Sources: [tutorial1/qlearn.py:8-92](), [tutorial1/README.md:137-161]()

### Cellular World Framework

The `cellular.py` module provides the foundational simulation framework:

```mermaid
graph TB
    subgraph "World Class"
        WORLD["World"] --> GRID["2D Grid Structure"]
        WORLD --> AGENTS["Agent Management"]
        WORLD --> DISPLAY["Display System"]
        WORLD --> UPDATE["Update Loop"]
    end
    
    subgraph "Cell Class"
        CELL["Cell"] --> COORDS["x, y coordinates"]
        CELL --> NEIGHBORS["Neighbor relationships"]
        CELL --> AGENTS_LIST["agents list"]
        CELL --> PROPS["Custom properties"]
    end
    
    subgraph "Agent Base Class"
        AGENT["Agent"] --> POSITION["cell reference"]
        AGENT --> DIRECTION["dir orientation"]
        AGENT --> MOVEMENT["Movement methods"]
        AGENT --> UPDATE_METHOD["update() method"]
    end
    
    WORLD --> CELL
    AGENTS --> AGENT
    GRID --> CELL
```

**Key Features:**
- **World loading**: Text file parsing in [tutorial1/cellular.py:167-192]()
- **Agent movement**: Directional navigation in [tutorial1/cellular.py:51-92]()
- **Neighbor calculation**: 8-directional connectivity in [tutorial1/cellular.py:222-248]()
- **Display system**: Pygame/Tkinter visualization in [tutorial1/cellular.py:475-644]()

Sources: [tutorial1/cellular.py:1-645](), [tutorial1/README.md:55-98]()

## Tutorial 2: Algorithm Comparison (SARSA vs Q-Learning)

Tutorial 2 demonstrates the difference between on-policy (SARSA) and off-policy (Q-learning) temporal difference learning using a cliff walking environment.

### Cliff World Environment Structure

```mermaid
graph LR
    subgraph "Cliff World Layout"
        START["S (Start)"] --> PATH1["Safe Path (top)"]
        START --> PATH2["Risky Path (bottom)"]
        PATH1 --> GOAL["G (Goal)"]
        PATH2 --> CLIFF["X (Cliff)"]
        CLIFF --> PENALTY["-100 reward"]
        GOAL --> SUCCESS["+50 reward"]
    end
    
    subgraph "Implementation Files"
        CLIFF_Q["cliff_Q.py"] --> QLEARN_ALG["QLearn algorithm"]
        CLIFF_S["cliff_S.py"] --> SARSA_ALG["Sarsa algorithm"]
        WORLD_DEF["worlds/cliff.txt"] --> LAYOUT["Cliff layout definition"]
    end
```

The cliff world uses a simpler state representation - just the agent's `(x, y)` coordinates rather than the complex neighborhood observation used in Tutorial 1.

Sources: [tutorial2/README.md:4-11](), [worlds/cliff.txt:1-7](), [tutorial2/cliff_Q.py:64-66]()

### SARSA Implementation

SARSA (State-Action-Reward-State-Action) differs from Q-learning in its update rule:

| Algorithm | Update Rule | Policy Type |
|-----------|-------------|-------------|
| **Q-Learning** | `Q(s,a) += α(r + γ max Q(s') - Q(s,a))` | Off-policy |
| **SARSA** | `Q(s,a) += α(r + γ Q(s',a') - Q(s,a))` | On-policy |

```mermaid
graph LR
    subgraph "SARSA Learning Cycle"
        S1["State s"] --> A1["Action a"]
        A1 --> R["Reward r"]
        R --> S2["State s'"]
        S2 --> A2["Action a'"]
        A2 --> UPDATE["Q(s,a) update"]
        UPDATE --> S1
    end
    
    subgraph "Key Difference"
        SARSA_UPDATE["Uses actual next action a'"] 
        QLEARN_UPDATE["Uses max Q(s') action"]
    end
```

The SARSA implementation in [tutorial2/sarsa.py] follows the same interface as Q-learning but uses the actual next action instead of the maximum Q-value for updates.

Sources: [tutorial2/README.md:15-31](), [tutorial2/cliff_S.py:48-64]()

### Behavioral Differences

The algorithms exhibit different exploration strategies:

**Q-Learning Behavior:**
- Learns optimal policy (shortest path along cliff edge)
- Higher risk-taking during exploration
- Faster convergence to optimal solution

**SARSA Behavior:**  
- Learns safer policy (longer path away from cliff)
- More conservative exploration
- Better performance in dangerous environments

**Performance Comparison (99,000 generations):**
| Method | Score | Cliff Falls |
|--------|-------|-------------|
| Q-learning | 57 | 15 |
| SARSA | 49 | 4 |

Sources: [tutorial2/README.md:55-72](), [img/rl_sarsa_q.gif](), [img/rl_sarsa_s.gif]()

## Common Components and Utilities

### World File Format

The tutorials use simple text-based world definitions:

```mermaid
graph TB
    subgraph "World File Symbols"
        X["'X' = Wall/Cliff"]
        DOT["'.' = Boundary wall"]  
        SPACE["' ' = Open space"]
        S["'S' = Start position"]
        G["'G' = Goal position"]
    end
    
    subgraph "Available Worlds"
        WACO["waco.txt"] --> COMPLEX["Complex maze world"]
        CLIFF["cliff.txt"] --> SIMPLE["Simple cliff navigation"]
        GRID["grid.txt"] --> REGULAR["Regular grid pattern"]
        CLIFFS["cliffs.txt"] --> VARIANT["Alternative cliff layout"]
    end
```

Sources: [worlds/waco.txt:1-12](), [worlds/cliff.txt:1-7](), [tutorial1/cellular.py:167-192]()

### Display and Visualization

The cellular framework includes multiple display backends:

- **PygameDisplay**: Hardware-accelerated graphics in [tutorial1/cellular.py:475-615]()
- **TkinterDisplay**: Cross-platform GUI in [tutorial1/cellular.py:292-474]()  
- **DummyDisplay**: Headless operation in [tutorial1/cellular.py:275-291]()

Sources: [tutorial1/cellular.py:635-644]()

## Getting Started

To run the basic tutorials:

**Tutorial 1 (Q-Learning):**
```bash
cd tutorial1
python egoMouseLook.py
```

**Tutorial 2 (SARSA vs Q-Learning):**
```bash
cd tutorial2  
python cliff_S.py  # SARSA
python cliff_Q.py  # Q-Learning
```

The simulations will first run a training phase (100,000 generations) followed by a visual demonstration of the learned behavior.

Sources: [tutorial1/README.md:268-274](), [tutorial2/README.md:75-83]()

---

# Page: Deep Learning Tutorials

# Deep Learning Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/README.md](tutorial11/README.md)
- [tutorial11/README.tex.md](tutorial11/README.tex.md)
- [tutorial11/code/cross_entropy_method.py](tutorial11/code/cross_entropy_method.py)
- [tutorial11/code/enjoy_mountaincar_dqn.py](tutorial11/code/enjoy_mountaincar_dqn.py)
- [tutorial11/trial.tex.md](tutorial11/trial.tex.md)
- [tutorial5/README.md](tutorial5/README.md)
- [tutorial5/dqn-cartpole.py](tutorial5/dqn-cartpole.py)
- [tutorial5/dqn-mountaincar.py](tutorial5/dqn-mountaincar.py)
- [tutorial5/evolutionary-ann-cartpole.py](tutorial5/evolutionary-ann-cartpole.py)
- [tutorial5/tests/dq-learning-experience-gym.py](tutorial5/tests/dq-learning-experience-gym.py)
- [tutorial5/tests/dq-learning-gym.py](tutorial5/tests/dq-learning-gym.py)

</details>



This document covers the deep learning tutorials in the reinforcement learning educational framework, focusing on the transition from tabular methods to neural network-based approaches. These tutorials demonstrate how to implement Deep Q-Networks (DQN) and other neural network-based RL algorithms for solving complex problems with large state spaces.

For basic tabular RL methods, see [Basic Tutorials](#3.1). For advanced policy gradient methods, see [Policy Methods Tutorials](#3.3).

## Overview

The deep learning tutorials address the fundamental limitation of tabular Q-learning: scalability to large state spaces. When dealing with raw pixel data or continuous state spaces, storing state-action pairs in lookup tables becomes computationally infeasible. Neural networks provide function approximation capabilities that enable RL algorithms to generalize across similar states.

The tutorials progress from basic Deep Q-Networks to comprehensive deep RL techniques, covering both value-based and policy-based methods with neural network function approximators.

## Tutorial 5: Deep Q-Networks Implementation

Tutorial 5 introduces Deep Q-Networks (DQN) as a solution to the scalability problem of tabular Q-learning. The tutorial demonstrates how neural networks can replace lookup tables for Q-value estimation.

### Core DQN Architecture

```mermaid
graph TB
    subgraph "DQN Implementation Architecture"
        ENV["Environment<br/>(CartPole/MountainCar)"]
        AGENT["DeepQ Agent"]
        MEMORY["Memory Buffer<br/>(Experience Replay)"]
        MAIN_NET["Main Network<br/>(Q-function)"]
        TARGET_NET["Target Network<br/>(Stable Targets)"]
    end
    
    subgraph "Neural Network Components"
        INPUT["Input Layer<br/>(State Features)"]
        HIDDEN1["Hidden Layer 1<br/>(Dense + ReLU)"]
        HIDDEN2["Hidden Layer 2<br/>(Dense + ReLU)"]
        OUTPUT["Output Layer<br/>(Q-values per Action)"]
    end
    
    subgraph "Training Process"
        EXPERIENCE["Experience<br/>(s, a, r, s')"]
        MINIBATCH["Mini-batch<br/>Sampling"]
        TARGET_CALC["Target Calculation<br/>(r + γ max Q')"]
        LOSS["MSE Loss<br/>Computation"]
        BACKPROP["Backpropagation<br/>& Weight Update"]
    end
    
    ENV --> AGENT
    AGENT --> MEMORY
    MEMORY --> MINIBATCH
    MINIBATCH --> TARGET_CALC
    TARGET_CALC --> LOSS
    LOSS --> BACKPROP
    BACKPROP --> MAIN_NET
    
    MAIN_NET --> INPUT
    INPUT --> HIDDEN1
    HIDDEN1 --> HIDDEN2
    HIDDEN2 --> OUTPUT
    
    TARGET_NET -.-> TARGET_CALC
    MAIN_NET -.-> TARGET_NET
```

The `DeepQ` class in [tutorial5/dqn-cartpole.py:78-296]() implements the core DQN algorithm with experience replay and target networks. The architecture uses separate main and target networks to stabilize training.

### Key Implementation Classes

```mermaid
graph LR
    subgraph "Core Classes"
        MEMORY_CLASS["Memory"]
        DEEPQ_CLASS["DeepQ"]
        EVOLUTION_CLASS["Evolution"]
    end
    
    subgraph "Memory Class Methods"
        ADD_MEMORY["addMemory()"]
        GET_MINIBATCH["getMiniBatch()"]
        GET_CURRENT_SIZE["getCurrentSize()"]
    end
    
    subgraph "DeepQ Class Methods"
        INIT_NETWORKS["initNetworks()"]
        CREATE_MODEL["createModel()"]
        GET_Q_VALUES["getQValues()"]
        SELECT_ACTION["selectAction()"]
        LEARN_MINIBATCH["learnOnMiniBatch()"]
        UPDATE_TARGET["updateTargetNetwork()"]
    end
    
    subgraph "Neural Network Operations"
        PREDICT["model.predict()"]
        FIT["model.fit()"]
        COMPILE["model.compile()"]
    end
    
    MEMORY_CLASS --> ADD_MEMORY
    MEMORY_CLASS --> GET_MINIBATCH
    MEMORY_CLASS --> GET_CURRENT_SIZE
    
    DEEPQ_CLASS --> INIT_NETWORKS
    DEEPQ_CLASS --> CREATE_MODEL
    DEEPQ_CLASS --> GET_Q_VALUES
    DEEPQ_CLASS --> SELECT_ACTION
    DEEPQ_CLASS --> LEARN_MINIBATCH
    DEEPQ_CLASS --> UPDATE_TARGET
    
    CREATE_MODEL --> COMPILE
    GET_Q_VALUES --> PREDICT
    LEARN_MINIBATCH --> FIT
```

Sources: [tutorial5/dqn-cartpole.py:31-77](), [tutorial5/dqn-cartpole.py:78-296]()

### Experience Replay Implementation

The `Memory` class implements experience replay, storing transitions and providing mini-batch sampling for training. This technique breaks the correlation between consecutive experiences and improves data efficiency.

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `states` | Store state observations | [tutorial5/dqn-cartpole.py:41]() |
| `actions` | Store selected actions | [tutorial5/dqn-cartpole.py:42]() |
| `rewards` | Store received rewards | [tutorial5/dqn-cartpole.py:43]() |
| `newStates` | Store next state observations | [tutorial5/dqn-cartpole.py:44]() |
| `finals` | Store terminal state flags | [tutorial5/dqn-cartpole.py:45]() |

The `getMiniBatch()` method randomly samples experiences for training, while `addMemory()` handles circular buffer management when memory capacity is exceeded.

Sources: [tutorial5/dqn-cartpole.py:31-77]()

### Network Architecture Configuration

The DQN implementation supports flexible network architectures through the `createModel()` method. Default configurations include:

```python
# Default hyperparameters from tutorial5/dqn-cartpole.py
epochs = 1000
steps = 100000
updateTargetNetwork = 10000
explorationRate = 1
minibatch_size = 128
learnStart = 128
learningRate = 0.00025
discountFactor = 0.99
memorySize = 1000000
```

The tutorial demonstrates various network architectures and their performance on CartPole:

| Architecture | 100 epochs | 500 epochs | 1000 epochs |
|--------------|------------|------------|-------------|
| [4x30x30x2] | 24 (17) | 200 (199) | 200 (168) |
| [4x300x300x2] | 106 (43) | 200 (199) | - |
| [4x30x30x30x2] | 71 (26) | 150 (184) | 120 (126) |

Sources: [tutorial5/README.md:14-32](), [tutorial5/dqn-cartpole.py:299-370]()

## Tutorial 11: Comprehensive Deep RL

Tutorial 11 provides a comprehensive review of state-of-the-art deep RL techniques based on the Deep RL Bootcamp. It covers advanced algorithms and theoretical foundations beyond basic DQN.

### Advanced DQN Variants

The tutorial covers several DQN improvements:

- **Double DQN**: Uses online network for action selection and target network for value estimation
- **Dueling DQN**: Separates value and advantage streams in network architecture
- **Distributional RL (C51)**: Models return distributions instead of expected values

### Policy Gradient Methods

Tutorial 11 extensively covers policy gradient methods as alternatives to value-based approaches:

#### Vanilla Policy Gradient (REINFORCE)

```mermaid
graph TB
    subgraph "Policy Gradient Training Loop"
        INIT["Initialize Policy θ<br/>and Baseline b"]
        COLLECT["Collect Trajectories<br/>Execute Current Policy"]
        COMPUTE["Compute Returns<br/>R_t = Σ γ^(t'-t) r_t'"]
        ADVANTAGE["Compute Advantage<br/>Â_t = R_t - b(s_t)"]
        REFIT["Re-fit Baseline<br/>Minimize ||b(s_t) - R_t||²"]
        UPDATE["Update Policy<br/>∇_θ log π(a_t|s_t,θ) Â_t"]
    end
    
    INIT --> COLLECT
    COLLECT --> COMPUTE
    COMPUTE --> ADVANTAGE
    ADVANTAGE --> REFIT
    REFIT --> UPDATE
    UPDATE --> COLLECT
```

The algorithm iteratively collects trajectories, computes advantages, and updates the policy using gradient ascent.

#### Advanced Policy Methods

- **TRPO (Trust Region Policy Optimization)**: Constrains policy updates using KL divergence
- **PPO (Proximal Policy Optimization)**: Simpler alternative to TRPO with clipped objectives
- **Natural Policy Gradients**: Uses Fisher Information Matrix for better optimization

Sources: [tutorial11/README.md:156-275](), [tutorial11/README.tex.md:156-275]()

### Cross-Entropy Method Implementation

Tutorial 11 includes a simple baseline implementation using the Cross-Entropy Method for comparison:

```mermaid
graph LR
    subgraph "Cross-Entropy Method Flow"
        INIT_PARAMS["Initialize μ, σ<br/>Parameter Distribution"]
        SAMPLE_POLICIES["Sample N Policies<br/>from Distribution"]
        EVALUATE["Evaluate Each Policy<br/>noisy_evaluation()"]
        SELECT_BEST["Select Top p Policies<br/>Based on Reward"]
        UPDATE_DIST["Update Distribution<br/>μ, σ from Best Policies"]
    end
    
    INIT_PARAMS --> SAMPLE_POLICIES
    SAMPLE_POLICIES --> EVALUATE
    EVALUATE --> SELECT_BEST
    SELECT_BEST --> UPDATE_DIST
    UPDATE_DIST --> SAMPLE_POLICIES
```

The `noisy_evaluation()` function in [tutorial11/code/cross_entropy_method.py:13-29]() implements policy evaluation, while parameter updates occur in [tutorial11/code/cross_entropy_method.py:62-64]().

Sources: [tutorial11/code/cross_entropy_method.py:1-73]()

## Multi-Environment Support

The deep learning tutorials demonstrate algorithms across multiple OpenAI Gym environments:

### Environment Implementations

| Environment | State Space | Action Space | DQN Implementation |
|-------------|-------------|--------------|-------------------|
| CartPole-v0 | Box(4,) | Discrete(2) | [tutorial5/dqn-cartpole.py]() |
| MountainCar-v0 | Box(2,) | Discrete(3) | [tutorial5/dqn-mountaincar.py]() |

### Hyperparameter Sensitivity Analysis

Tutorial 5 includes experiments on hyperparameter sensitivity:

#### Network Architecture Impact
Different hidden layer configurations show varying performance, with deeper networks not always performing better due to overfitting in simple environments.

#### Reward Engineering
The tutorial compares default environment rewards versus shaped rewards, finding that DQN is less sensitive to reward shaping compared to tabular methods.

Sources: [tutorial5/README.md:26-46](), [tutorial5/dqn-mountaincar.py:297-384]()

## Alternative Approaches

### Evolutionary Neural Networks

Tutorial 5 includes an evolutionary approach as a non-RL baseline in [tutorial5/evolutionary-ann-cartpole.py](). The `Evolution` class implements genetic algorithms for neural network weight optimization:

```mermaid
graph TB
    subgraph "Evolutionary Algorithm Components"
        INIT_AGENTS["initAgents()<br/>Create Population"]
        EVALUATE["updateFitnessValuesForEpoch()<br/>Evaluate Each Agent"]
        SELECT["selectBest()<br/>Choose Top 50%"]
        REPRODUCE["createNewPopulation()<br/>Crossover & Mutation"]
    end
    
    subgraph "Genetic Operations"
        CROSSOVER["crossover()<br/>Combine Parent Weights"]
        MUTATE["mutate()<br/>Add Random Noise"]
        FITNESS["tryAgent()<br/>Multi-Episode Evaluation"]
    end
    
    INIT_AGENTS --> EVALUATE
    EVALUATE --> SELECT
    SELECT --> REPRODUCE
    REPRODUCE --> EVALUATE
    
    REPRODUCE --> CROSSOVER
    REPRODUCE --> MUTATE
    EVALUATE --> FITNESS
```

The evolutionary approach provides good results quickly but lacks the robustness of gradient-based methods.

Sources: [tutorial5/evolutionary-ann-cartpole.py:98-428]()

## Practical Implementation Guidelines

### Training Configuration

The tutorials provide practical guidance for hyperparameter selection:

- **Exploration Schedule**: Start with high ε (1.0) and decay gradually
- **Learning Rate**: Use 0.00025 for stable training
- **Batch Size**: 128 samples per mini-batch
- **Memory Size**: 1M transitions for sufficient experience diversity
- **Target Network Updates**: Every 10,000 steps for stability

### Debugging and Visualization

Key metrics to monitor during training:
- Episode lengths and rewards
- Q-value distributions
- Loss convergence
- Exploration rate decay

The implementations include rendering capabilities and score tracking for monitoring training progress.

Sources: [tutorial5/dqn-cartpole.py:299-370](), [tutorial11/README.md:276-377]()

---

# Page: Policy Methods Tutorials

# Policy Methods Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/code/train_cartpole_pg.py](tutorial11/code/train_cartpole_pg.py)
- [tutorial12/README.md](tutorial12/README.md)
- [tutorial12/README.tex.md](tutorial12/README.tex.md)
- [tutorial12/code/plotting.py](tutorial12/code/plotting.py)
- [tutorial12/code/train_cartpole_pg.py](tutorial12/code/train_cartpole_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg.py](tutorial12/code/train_mountaincar_continuous_pg.py)
- [tutorial12/code/train_mountaincar_continuous_pg_baselines.py](tutorial12/code/train_mountaincar_continuous_pg_baselines.py)
- [tutorial12/tex/5adb523f872c74e09aef72f6f60f99d2.svg](tutorial12/tex/5adb523f872c74e09aef72f6f60f99d2.svg)
- [tutorial12/tex/c0295aa23ffaa25a05c433933a82a379.svg](tutorial12/tex/c0295aa23ffaa25a05c433933a82a379.svg)
- [tutorial12/tex/dbaa151e1b14c7296964194eb07b7a5b.svg](tutorial12/tex/dbaa151e1b14c7296964194eb07b7a5b.svg)
- [tutorial15/README.md](tutorial15/README.md)

</details>



This section provides hands-on implementations of policy gradient methods through practical coding examples. The tutorials progress from basic REINFORCE algorithms to more sophisticated Actor-Critic methods, covering both discrete and continuous action spaces. For theoretical foundations of policy methods, see [Policy-Based Methods](#2.2). For advanced policy optimization techniques beyond basic gradients, see [Advanced Tutorials](#3.4).

## Tutorial Overview and Learning Path

The policy methods tutorials are structured to build understanding progressively, starting with fundamental concepts and moving to practical implementations with variance reduction techniques.

```mermaid
graph TD
    Theory["Policy Gradient Theory<br/>REINFORCE Algorithm"] --> Discrete["Discrete Implementation<br/>CartPole Environment"]
    Discrete --> Continuous["Continuous Implementation<br/>MountainCar Environment"] 
    Continuous --> ActorCritic["Actor-Critic Methods<br/>Variance Reduction"]
    ActorCritic --> Issues["Implementation Issues<br/>Network Architecture"]
    
    Theory --> VPG["Vanilla Policy Gradient<br/>Mathematical Foundation"]
    VPG --> Baseline["Baseline Subtraction<br/>Variance Reduction"]
    Baseline --> Discrete
    
    subgraph "Code Implementations"
        CartPole["train_cartpole_pg.py<br/>Discrete Actions"]
        MountainCar["train_mountaincar_continuous_pg.py<br/>Continuous Actions"]
        Baselines["train_mountaincar_continuous_pg_baselines.py<br/>Baselines Integration"]
    end
    
    Discrete --> CartPole
    Continuous --> MountainCar
    ActorCritic --> Baselines
```

Sources: [tutorial12/README.tex.md:1-170](), [tutorial12/code/train_cartpole_pg.py:1-259](), [tutorial12/code/train_mountaincar_continuous_pg.py:1-367]()

## Theoretical Foundation Implementation

The tutorials implement the core REINFORCE algorithm with baseline subtraction for variance reduction. The mathematical foundation translates directly into algorithmic steps implemented in the code.

### REINFORCE Algorithm Components

```mermaid
graph LR
    subgraph "Mathematical Concepts"
        PolicyGrad["Policy Gradient<br/>∇θJ(θ)"]
        LogProb["Log Probability<br/>∇θ log π(a|s,θ)"]
        Advantage["Advantage<br/>R_t - b(s_t)"]
        Baseline["Baseline<br/>b(s_t)"]
    end
    
    subgraph "Code Implementation"
        PolicyNet["policy_gradient()<br/>Neural Network"]
        ValueNet["value_gradient()<br/>Critic Network"]
        LossCalc["eligibility<br/>Log Prob * Advantage"]
        BaselineUpdate["baseline optimization<br/>MSE Loss"]
    end
    
    PolicyGrad --> PolicyNet
    LogProb --> LossCalc
    Advantage --> LossCalc
    Baseline --> ValueNet
    ValueNet --> BaselineUpdate
```

The core algorithm follows this pseudocode structure implemented across multiple functions:

| Algorithm Step | Code Implementation | File Location |
|---|---|---|
| Initialize policy parameters | `policy_gradient()` function | [tutorial12/code/train_cartpole_pg.py:61-96]() |
| Initialize baseline | `value_gradient()` function | [tutorial12/code/train_cartpole_pg.py:98-129]() |
| Collect trajectories | Main episode loop | [tutorial12/code/train_cartpole_pg.py:165-184]() |
| Calculate returns | Monte Carlo return calculation | [tutorial12/code/train_cartpole_pg.py:190-198]() |
| Update baseline | Value function optimization | [tutorial12/code/train_cartpole_pg.py:218-221]() |
| Update policy | Policy gradient step | [tutorial12/code/train_cartpole_pg.py:231-232]() |

Sources: [tutorial12/README.tex.md:44-150](), [tutorial12/code/train_cartpole_pg.py:25-51]()

## Discrete Action Space Implementation

The discrete implementation demonstrates REINFORCE with baseline on the CartPole environment, using a simple linear policy network with softmax output.

### CartPole Policy Gradient Architecture

```mermaid
graph TB
    subgraph "Environment Interface"
        Env["gym.make('CartPole-v0')<br/>4D State Space"]
        StateVec["obs_vector<br/>np.expand_dims(observation)"]
        Action["action selection<br/>random sampling from probs"]
    end
    
    subgraph "Policy Network"
        PolicyParams["policy_parameters<br/>[4,2] weight matrix"]
        Linear["tf.matmul(state, params)<br/>linear transformation"]
        Softmax["tf.nn.softmax(linear)<br/>action probabilities"]
    end
    
    subgraph "Value Network"
        ValueW1["w1: [4,10] weights<br/>w2: [10,1] weights"]
        ValueHidden["h1 = tf.nn.relu<br/>hidden layer"]
        ValueOut["calculated value<br/>state value estimate"]
    end
    
    subgraph "Training Loop"
        Collect["collect trajectories<br/>states, actions, rewards"]
        Returns["calculate returns<br/>discounted future rewards"]
        Advantages["advantages<br/>returns - baseline"]
        PolicyUpdate["policy gradient<br/>log_prob * advantages"]
        ValueUpdate["value function<br/>MSE(predicted, returns)"]
    end
    
    Env --> StateVec
    StateVec --> PolicyParams
    PolicyParams --> Linear
    Linear --> Softmax
    Softmax --> Action
    
    StateVec --> ValueW1
    ValueW1 --> ValueHidden
    ValueHidden --> ValueOut
    
    Action --> Collect
    Collect --> Returns
    Returns --> Advantages
    ValueOut --> Advantages
    Advantages --> PolicyUpdate
    Returns --> ValueUpdate
```

The discrete implementation uses a simple architecture where the policy network is just a linear layer followed by softmax, while the value network has one hidden layer with ReLU activation.

Sources: [tutorial12/code/train_cartpole_pg.py:61-129](), [tutorial12/code/train_cartpole_pg.py:152-234]()

## Continuous Action Space Implementation  

The continuous implementation extends the approach to handle continuous action spaces using Gaussian policies with learnable mean and standard deviation parameters.

### MountainCar Continuous Policy Architecture

```mermaid
graph TB
    subgraph "Feature Processing"
        RawState["env.observation_space<br/>2D continuous state"]
        Scaler["StandardScaler<br/>zero mean, unit variance"]
        Featurizer["RBFSampler pipeline<br/>4 different gamma values"]
        Features["400D feature vector<br/>featurized state representation"]
    end
    
    subgraph "Policy Estimator"
        PolicyState["self.state<br/>tf.placeholder([400])"]
        MuNet["fully_connected<br/>linear layer to mu"]
        SigmaNet["fully_connected<br/>linear layer to sigma"]
        SigmaProcess["tf.nn.softplus(sigma)<br/>ensure positive variance"]
        NormalDist["tf.contrib.distributions.Normal<br/>Gaussian policy"]
        ActionSample["normal_dist._sample_n(1)<br/>action sampling"]
        ActionClip["tf.clip_by_value<br/>respect action bounds"]
    end
    
    subgraph "Value Estimator"
        ValueState["self.state<br/>tf.placeholder([400])"]
        ValueNet["fully_connected<br/>linear layer to value"]
        ValueEst["value_estimate<br/>state value prediction"]
    end
    
    subgraph "Loss Functions"
        PolicyLoss["-normal_dist.log_prob(action) * target<br/>policy gradient loss"]
        EntropyBonus["-1e-1 * normal_dist.entropy()<br/>exploration bonus"]
        ValueLoss["tf.squared_difference<br/>MSE for value function"]
    end
    
    RawState --> Scaler
    Scaler --> Featurizer  
    Featurizer --> Features
    Features --> PolicyState
    Features --> ValueState
    
    PolicyState --> MuNet
    PolicyState --> SigmaNet
    MuNet --> NormalDist
    SigmaNet --> SigmaProcess
    SigmaProcess --> NormalDist
    NormalDist --> ActionSample
    ActionSample --> ActionClip
    
    ValueState --> ValueNet
    ValueNet --> ValueEst
    
    NormalDist --> PolicyLoss
    NormalDist --> EntropyBonus
    ValueEst --> ValueLoss
```

The continuous implementation uses feature preprocessing with RBF kernels to transform the 2D state space into a 400-dimensional feature space, then uses separate linear networks for policy mean/variance and value estimation.

Sources: [tutorial12/code/train_mountaincar_continuous_pg.py:36-152](), [tutorial12/code/train_mountaincar_continuous_pg.py:67-117]()

## Actor-Critic Training Loop

The training process implements the standard actor-critic algorithm with TD error as the advantage estimate, providing lower variance than pure REINFORCE.

### Training Process Flow

```mermaid
graph LR
    subgraph "Episode Execution"
        Reset["env.reset()<br/>initialize episode"]
        Predict["estimator_policy.predict()<br/>sample action from policy"]  
        Step["env.step(action)<br/>environment transition"]
        Store["store transition<br/>(s, a, r, s', done)"]
    end
    
    subgraph "TD Learning Updates"
        ValueNext["estimator_value.predict(next_state)<br/>V(s')"]
        TDTarget["td_target = r + γ * V(s')<br/>temporal difference target"]
        TDError["td_error = td_target - V(s)<br/>advantage estimate"]
        ValueUpdate["estimator_value.update(s, td_target)<br/>critic update"]
        PolicyUpdate["estimator_policy.update(s, td_error, a)<br/>actor update"]
    end
    
    subgraph "Logging and Control"
        Summary["tf.Summary<br/>tensorboard logging"]
        DoneCheck["episode termination<br/>reset if done"]
        Progress["logger.record_tabular<br/>progress tracking"]
    end
    
    Reset --> Predict
    Predict --> Step  
    Step --> Store
    Store --> ValueNext
    ValueNext --> TDTarget
    TDTarget --> TDError
    TDError --> ValueUpdate
    TDError --> PolicyUpdate
    PolicyUpdate --> Summary
    Step --> DoneCheck
    DoneCheck --> Progress
    DoneCheck --> Reset
```

The actor-critic approach updates both networks at each step rather than waiting for episode completion, using the TD error as an unbiased advantage estimate.

Sources: [tutorial12/code/train_mountaincar_continuous_pg.py:154-321](), [tutorial12/code/train_mountaincar_continuous_pg.py:277-288]()

## Implementation Issues and Solutions

The tutorials reveal common implementation challenges, particularly around network architecture choices and their impact on learning performance.

### Network Architecture Problems

| Issue | Original Implementation | Improved Approach |
|---|---|---|
| Network Depth | Linear classifiers only | 2+ hidden layers |
| Hidden Units | No hidden layers | 32-64 units per layer |
| Activation Functions | None (linear) | `tf.nn.tanh` or `tf.nn.relu` |
| Weight Initialization | `tf.zeros_initializer` | Proper random initialization |

The analysis in [tutorial15/README.md:14-72]() shows that using linear classifiers for both policy and value networks severely limits learning capability compared to multi-layer networks used in other policy gradient methods like PPO and TRPO.

### Comparison with Advanced Methods

```mermaid
graph LR
    subgraph "VPG Issues"
        LinearPolicy["Linear Policy Network<br/>No hidden layers"]
        LinearValue["Linear Value Network<br/>Limited approximation"]
        PoorPerf["Poor Performance<br/>Learning instability"]
    end
    
    subgraph "Advanced Methods"
        PPO["PPO: 2 hidden layers<br/>64 units, tanh activation"]
        TRPO["TRPO: 2 hidden layers<br/>32 units, tanh activation"] 
        DDPG["DDPG: 2 hidden layers<br/>64 units, relu activation"]
    end
    
    subgraph "Solutions"
        DeepPolicy["Deep Policy Network<br/>2+ layers, 64 units"]
        DeepValue["Deep Value Network<br/>Better function approximation"]
        StableLearn["Stable Learning<br/>Improved convergence"]
    end
    
    LinearPolicy --> PoorPerf
    LinearValue --> PoorPerf
    PPO --> DeepPolicy
    TRPO --> DeepPolicy
    DDPG --> DeepPolicy
    DeepPolicy --> StableLearn
    DeepValue --> StableLearn
```

Sources: [tutorial15/README.md:1-104](), [tutorial15/README.md:55-74]()

## Code Structure and Usage

The tutorials provide both standalone implementations and integration with the OpenAI Baselines library for comparison and validation.

### File Organization

| File | Purpose | Key Components |
|---|---|---|
| `train_cartpole_pg.py` | Discrete VPG implementation | `policy_gradient()`, `value_gradient()`, `run_episode()` |
| `train_mountaincar_continuous_pg.py` | Continuous Actor-Critic | `PolicyEstimator`, `ValueEstimator`, `learn()` |
| `train_mountaincar_continuous_pg_baselines.py` | Baselines integration | Uses `baselines.vpg` module |
| `plotting.py` | Visualization utilities | `EpisodeStats`, `plot_episode_stats()` |

The implementations follow a consistent pattern of separate policy and value estimators with coordinated training loops, making them suitable for educational purposes and experimentation.

Sources: [tutorial12/code/train_cartpole_pg.py:1-259](), [tutorial12/code/train_mountaincar_continuous_pg.py:1-367](), [tutorial12/code/train_mountaincar_continuous_pg_baselines.py:1-35](), [tutorial12/code/plotting.py:1-100]()

---

# Page: Advanced Tutorials

# Advanced Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tutorial10/README.md](tutorial10/README.md)
- [tutorial10/gps/gui/gps_training_gui.py](tutorial10/gps/gui/gps_training_gui.py)
- [tutorial10/gps_illustration.png](tutorial10/gps_illustration.png)
- [tutorial10/gps_notebook.ipynb](tutorial10/gps_notebook.ipynb)
- [tutorial10/gps_notebook_box2d_arm_example.ipynb](tutorial10/gps_notebook_box2d_arm_example.ipynb)
- [tutorial10/gps_pb2.py](tutorial10/gps_pb2.py)
- [tutorial10/gps_testenv.png](tutorial10/gps_testenv.png)
- [tutorial10/trajectory_optimization.png](tutorial10/trajectory_optimization.png)
- [tutorial7/README.md](tutorial7/README.md)
- [tutorial8/README.md](tutorial8/README.md)
- [tutorial8/imgs/doom_random.gif](tutorial8/imgs/doom_random.gif)

</details>



This section covers sophisticated reinforcement learning techniques that represent the cutting edge of the field, including Guided Policy Search (GPS), robotics integration with ROS and Gazebo, and advanced deep learning environments. These tutorials build upon the foundational concepts from basic and deep learning tutorials to demonstrate state-of-the-art methods for complex control problems.

For foundational RL algorithms, see [Core Algorithms](#2). For basic learning progression, see [Basic Tutorials](#3.1) and [Deep Learning Tutorials](#3.2).

## Guided Policy Search (Tutorial 10)

Guided Policy Search represents a sophisticated approach that transforms reinforcement learning policy search into a supervised learning problem. The implementation demonstrates how linear-Gaussian controllers can be optimized and used to train neural network policies through trajectory-centric algorithms.

### GPS Algorithm Architecture

```mermaid
graph TB
    subgraph "GPS Core Components"
        Sample["Sample<br/>Trajectory Storage"]
        SampleList["SampleList<br/>Batch Management"]
        Dynamics["Dynamics<br/>System Model"]
        GMM["GMM<br/>Gaussian Mixture Model"]
    end
    
    subgraph "Dynamics Hierarchy"
        DynamicsBase["Dynamics<br/>Abstract Base"]
        DynamicsPriorGMM["DynamicsPriorGMM<br/>GMM-based Prior"]
        DynamicsLRPrior["DynamicsLRPrior<br/>Linear Regression with Prior"]
    end
    
    subgraph "Training Infrastructure"
        GPSTrainingGUI["GPSTrainingGUI<br/>Training Interface"]
        ActionPanel["ActionPanel<br/>Control Interface"]
        MeanPlotter["MeanPlotter<br/>Cost Visualization"]
        Plotter3D["Plotter3D<br/>Trajectory Visualization"]
    end
    
    subgraph "Data Flow"
        ProtocolBuffers["gps_pb2<br/>Data Serialization"]
        SampleTypes["SampleType Enums<br/>ACTION, JOINT_ANGLES, etc."]
    end
    
    Sample --> SampleList
    DynamicsBase --> DynamicsPriorGMM
    DynamicsBase --> DynamicsLRPrior
    DynamicsPriorGMM --> GMM
    DynamicsLRPrior --> DynamicsPriorGMM
    
    GPSTrainingGUI --> ActionPanel
    GPSTrainingGUI --> MeanPlotter
    GPSTrainingGUI --> Plotter3D
    
    Sample --> ProtocolBuffers
    ProtocolBuffers --> SampleTypes
```

Sources: [tutorial10/gps_notebook.ipynb:162-258](), [tutorial10/gps/gui/gps_training_gui.py:38-155](), [tutorial10/gps_pb2.py:124-245]()

### Core Data Structures

The GPS implementation centers around several key classes that manage trajectory data and system dynamics:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Sample` | Stores single trajectory data | `get_X()`, `get_U()`, `get_obs()` |
| `SampleList` | Manages collections of samples | `get_X()`, `get_U()`, `get_samples()` |
| `GMM` | Gaussian mixture modeling | `update()`, `inference()`, `estep()` |
| `DynamicsPriorGMM` | GMM-based dynamics prior | `update()`, `eval()`, `initial_state()` |
| `DynamicsLRPrior` | Linear regression dynamics | `fit()`, `update_prior()`, `get_prior()` |

Sources: [tutorial10/gps_notebook.ipynb:162-324](), [tutorial10/gps_notebook.ipynb:654-767](), [tutorial10/gps_notebook.ipynb:787-838]()

### GPS Training Loop

```mermaid
graph LR
    subgraph "GPS Training Cycle"
        A["Generate Trajectories<br/>p_i(τ)"] --> B["Fit Dynamics<br/>p_i(x_{t+1}|x_t,u_t)"]
        B --> C["Update Controllers<br/>p_i(u_t|x_t)"]
        C --> D["Train Policy<br/>π_θ(u_t|o_t)"]
        D --> E["Evaluate Performance<br/>Cost Analysis"]
        E --> A
    end
    
    subgraph "Data Components"
        F["Linear-Gaussian Controllers"]
        G["Trajectory Samples"]
        H["Neural Network Policy"]
        I["System Dynamics Model"]
    end
    
    A --> G
    C --> F
    D --> H
    B --> I
```

Sources: [tutorial10/gps_notebook.ipynb:40-50](), [tutorial10/gps/gui/gps_training_gui.py:266-342]()

### Implementation Components

The GPS framework includes several utility functions and classes for mathematical operations:

```mermaid
graph TB
    subgraph "Mathematical Utilities"
        gauss_fit_joint_prior["gauss_fit_joint_prior()<br/>Gaussian fitting with prior"]
        logsum["logsum()<br/>Numerically stable log-sum"]
        finite_differences["finite_differences()<br/>Gradient computation"]
    end
    
    subgraph "System Utilities"
        BundleType["BundleType<br/>Mutable record structure"]
        check_shape["check_shape()<br/>Array validation"]
        IterationData["IterationData<br/>Training iteration storage"]
        TrajectoryInfo["TrajectoryInfo<br/>Trajectory metadata"]
    end
    
    subgraph "GUI Infrastructure"
        Textbox["Textbox<br/>Text display component"]
        ImageVisualizer["ImageVisualizer<br/>ROS image display"]
        buffered_axis_limits["buffered_axis_limits()<br/>Plot limit calculation"]
    end
    
    gauss_fit_joint_prior --> DynamicsLRPrior
    logsum --> GMM
    BundleType --> IterationData
    BundleType --> TrajectoryInfo
```

Sources: [tutorial10/gps_notebook.ipynb:119-141](), [tutorial10/gps_notebook.ipynb:864-920](), [tutorial10/gps/gui/gps_training_gui.py:24-31]()

## Robotics Integration (Tutorial 7)

Tutorial 7 demonstrates advanced integration between reinforcement learning and robotics through ROS (Robot Operating System) and Gazebo simulation. This tutorial extends OpenAI Gym to work with robotic hardware and realistic physics simulations.

### Robotics Architecture

```mermaid
graph TB
    subgraph "Software Stack"
        OpenAIGym["OpenAI Gym<br/>RL Environment Interface"]
        ROS["ROS<br/>Robot Operating System"]
        Gazebo["Gazebo<br/>Physics Simulator"]
    end
    
    subgraph "Robot Platforms"
        ErleCopter["Erle-Copter<br/>Quadcopter Platform"]
        ErleRover["Erle-Rover<br/>Ground Robot"]
        Turtlebot["Turtlebot<br/>Mobile Robot"]
    end
    
    subgraph "RL Algorithm"
        QLearn["QLearn Class<br/>Q-Learning Implementation"]
        Environment["GazeboCircuit2TurtlebotLidar-v0<br/>Specific Environment"]
    end
    
    subgraph "Data Flow"
        LIDAR["LIDAR Sensor Data"]
        Actions["Robot Actions"]
        Rewards["Environment Rewards"]
    end
    
    OpenAIGym --> ROS
    ROS --> Gazebo
    Gazebo --> ErleCopter
    Gazebo --> ErleRover
    Gazebo --> Turtlebot
    
    QLearn --> Environment
    Environment --> OpenAIGym
    
    LIDAR --> QLearn
    QLearn --> Actions
    Environment --> Rewards
```

Sources: [tutorial7/README.md:13-31](), [tutorial7/README.md:47-101]()

### QLearn Implementation

The robotics tutorial implements a custom Q-Learning algorithm specifically designed for robotic control:

| Method | Purpose | Implementation Details |
|--------|---------|----------------------|
| `getQ(state, action)` | Retrieve Q-value | Returns stored Q-value or 0.0 default |
| `learnQ(state, action, reward, value)` | Update Q-value | Implements Q-learning update rule |
| `chooseAction(state)` | Action selection | ε-greedy with random tie-breaking |
| `learn(state1, action1, reward, state2)` | Experience learning | Complete Q-learning step |

Sources: [tutorial7/README.md:60-100]()

### Environment Integration

The tutorial demonstrates complete integration with robot simulation environments:

```mermaid
graph LR
    subgraph "Training Loop"
        A["env.reset()<br/>Initialize Episode"] --> B["env.step(action)<br/>Execute Action"]
        B --> C["Process Observation<br/>LIDAR Data"]
        C --> D["qlearn.chooseAction()<br/>Select Next Action"]
        D --> E["qlearn.learn()<br/>Update Q-Values"]
        E --> B
    end
    
    subgraph "Environment Components"
        F["Gazebo Simulator"]
        G["ROS Topics"]
        H["Robot Sensors"]
        I["Physics Engine"]
    end
    
    A --> F
    B --> G
    C --> H
    F --> I
```

Sources: [tutorial7/README.md:105-153]()

## Advanced Deep RL Environments (Tutorial 8)

Tutorial 8 explores applying deep reinforcement learning to complex visual environments, specifically using the DOOM game engine as a testing platform. While marked as unfinished, it demonstrates the setup for vision-based RL tasks.

### DOOM Environment Specifications

The DOOM environment provides a challenging visual RL testbed:

| Component | Specification | Details |
|-----------|---------------|---------|
| Action Space | `High-Low43` | 43-dimensional binary action vector |
| Observation Space | `Box(480, 640, 3)` | RGB images at 640×480 resolution |
| Key Actions | Binary controls | Attack, left movement, right movement |
| Environment ID | `DoomBasic-v0` | OpenAI Gym environment identifier |

Sources: [tutorial8/README.md:9-36]()

### Action Mapping

```mermaid
graph LR
    subgraph "Action Encoding"
        A["43-Bit Action Vector"] --> B["action_attack[0] = True"]
        A --> C["action_right[10] = True"]
        A --> D["action_left[11] = True"]
    end
    
    subgraph "Game Actions"
        B --> E["Attack/Fire"]
        C --> F["Move Right"]
        D --> G["Move Left"]
    end
    
    subgraph "Environment Interface"
        H["env.action_space.sample()"] --> I["Random Action"]
        J["env.step(action)"] --> K["Execute Action"]
        K --> L["Return: observation, reward, done, info"]
    end
```

Sources: [tutorial8/README.md:23-36](), [tutorial8/README.md:44-57]()

## Advanced Tutorial Integration

These advanced tutorials demonstrate the progression from basic RL concepts to sophisticated real-world applications:

```mermaid
graph TB
    subgraph "Learning Progression"
        Basic["Basic Tutorials<br/>Tabular Methods"] --> Deep["Deep Learning Tutorials<br/>Neural Networks"]
        Deep --> Advanced["Advanced Tutorials<br/>Sophisticated Methods"]
    end
    
    subgraph "Advanced Techniques"
        GPS["Guided Policy Search<br/>Trajectory Optimization"]
        Robotics["ROS/Gazebo Integration<br/>Real-world Applications"]
        Vision["Visual RL<br/>Complex Observations"]
    end
    
    subgraph "Implementation Complexity"
        Simple["Simple Environments"] --> Complex["Complex Dynamics"]
        Complex --> RealWorld["Real-world Systems"]
    end
    
    Advanced --> GPS
    Advanced --> Robotics
    Advanced --> Vision
    
    GPS --> RealWorld
    Robotics --> RealWorld
    Vision --> Complex
```

Sources: [tutorial10/README.md:1-5](), [tutorial7/README.md:1-11](), [tutorial8/README.md:1-4]()

The advanced tutorials represent the culmination of the educational progression, bridging theoretical RL concepts with practical implementation challenges in robotics, computer vision, and complex control systems. They demonstrate how sophisticated algorithms like GPS can be implemented with proper software architecture and how RL can be applied to real robotic systems through simulation frameworks.

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py](tutorial11/code/enjoy_mountaincar_continuous_ppo1.py)
- [tutorial11/code/random_pendulum.py](tutorial11/code/random_pendulum.py)
- [tutorial11/code/train_mountaincar_continuous_ppo1.py](tutorial11/code/train_mountaincar_continuous_ppo1.py)
- [tutorial12/code/train_pendulum_pg.py](tutorial12/code/train_pendulum_pg.py)
- [tutorial14/code/benchmark_mountaincar.sh](tutorial14/code/benchmark_mountaincar.sh)
- [tutorial14/code/benchmark_pendulum.sh](tutorial14/code/benchmark_pendulum.sh)
- [tutorial14/code/train_ddpg.py](tutorial14/code/train_ddpg.py)
- [tutorial14/code/train_deepqnaf.py](tutorial14/code/train_deepqnaf.py)
- [tutorial14/code/train_ppo1.py](tutorial14/code/train_ppo1.py)
- [tutorial14/code/train_ppo2.py](tutorial14/code/train_ppo2.py)
- [tutorial14/code/train_trpo.py](tutorial14/code/train_trpo.py)
- [tutorial14/code/train_vpg.py](tutorial14/code/train_vpg.py)

</details>



This document provides practical guidance for implementing, training, and evaluating reinforcement learning algorithms in this repository. It covers the training scripts, environment setup, and benchmarking tools necessary to run experiments and compare algorithm performance.

For theoretical background on the algorithms themselves, see [Core Algorithms](#2). For step-by-step learning tutorials, see [Tutorials](#3). For robotics-specific implementation details, see [Robotics Integration](#5).

## Training Scripts

The repository provides standardized training scripts for each major RL algorithm, designed to work with OpenAI Gym environments and the OpenAI Baselines library. All training scripts follow a consistent pattern of command-line argument parsing, environment creation, and algorithm-specific configuration.

### Script Architecture

```mermaid
graph TD
    subgraph "Training Script Pattern"
        ARG["argparse.ArgumentParser()"]
        ENV["gym.make(environment)"]
        ALG["Algorithm-specific setup"]
        TRAIN["Training loop"]
        LOG["Logging & model saving"]
    end
    
    subgraph "Common Arguments"
        ENV_ARG["--environment"]
        TIME_ARG["--num_timesteps"] 
        SEED_ARG["--seed"]
    end
    
    subgraph "Algorithm Implementations"
        VPG_SCRIPT["train_vpg.py"]
        PPO1_SCRIPT["train_ppo1.py"]
        PPO2_SCRIPT["train_ppo2.py"]
        DDPG_SCRIPT["train_ddpg.py"]
        TRPO_SCRIPT["train_trpo.py"]
    end
    
    ARG --> ENV_ARG
    ARG --> TIME_ARG
    ARG --> SEED_ARG
    
    ENV_ARG --> ENV
    ENV --> ALG
    ALG --> TRAIN
    TRAIN --> LOG
    
    VPG_SCRIPT --> ARG
    PPO1_SCRIPT --> ARG
    PPO2_SCRIPT --> ARG
    DDPG_SCRIPT --> ARG
    TRPO_SCRIPT --> ARG
```

Sources: [tutorial14/code/train_vpg.py:6-10](), [tutorial14/code/train_ppo1.py:6-10](), [tutorial14/code/train_ppo2.py:11-16](), [tutorial14/code/train_ddpg.py:17-26](), [tutorial14/code/train_trpo.py:12-17]()

### Policy Gradient Methods

The policy gradient training scripts utilize the OpenAI Baselines implementations with consistent interfaces:

**Vanilla Policy Gradient (VPG)**
- Script: `train_vpg.py`
- Uses `baselines.vpg` module with `PolicyEstimator` and `ValueEstimator` classes
- Configuration: [tutorial14/code/train_vpg.py:16-17]()
- Training call: [tutorial14/code/train_vpg.py:21-25]()

**Proximal Policy Optimization (PPO1)**
- Script: `train_ppo1.py` 
- Uses `baselines.ppo1.mlp_policy.MlpPolicy` and `pposgd_simple.learn`
- Policy function factory: [tutorial14/code/train_ppo1.py:17-19]()
- Training configuration: [tutorial14/code/train_ppo1.py:20-34]()

**Proximal Policy Optimization (PPO2)**
- Script: `train_ppo2.py`
- Uses vectorized environments with `DummyVecEnv` and `VecNormalize`
- Environment setup: [tutorial14/code/train_ppo2.py:24-32]()
- Training call: [tutorial14/code/train_ppo2.py:36-42]()

### Actor-Critic Methods

**Deep Deterministic Policy Gradients (DDPG)**
- Script: `train_ddpg.py`
- Complex configuration with noise types and MPI support
- Memory buffer: [tutorial14/code/train_ddpg.py:94]()
- Actor/Critic models: [tutorial14/code/train_ddpg.py:95-96]()
- Training call: [tutorial14/code/train_ddpg.py:117-141]()

**Trust Region Policy Optimization (TRPO)**
- Script: `train_trpo.py`
- Uses MPI for distributed training
- Policy function: [tutorial14/code/train_trpo.py:32-34]()
- Training call: [tutorial14/code/train_trpo.py:40-46]()

### Output Directory Structure

All training scripts save outputs to `/tmp/experiments/{environment}/{algorithm}/` with the following structure:

| Directory | Contents |
|-----------|----------|
| `/tmp/experiments/` | Root experiments directory |
| `/{environment}/` | Environment-specific subdirectory |
| `/{algorithm}/` | Algorithm-specific results |
| `/models/` | Saved model checkpoints |
| `/logs/` | Tensorboard logs |

Sources: [tutorial14/code/train_vpg.py:25](), [tutorial14/code/train_ppo1.py:34](), [tutorial14/code/train_ppo2.py:42]()

## Environments

The repository supports multiple environment types through standardized interfaces, primarily using OpenAI Gym environments with some custom cellular world implementations.

### Environment Types and Usage

```mermaid
graph LR
    subgraph "Environment Categories"
        CONTINUOUS["Continuous Control"]
        DISCRETE["Discrete Control"]
        CUSTOM["Custom Environments"]
    end
    
    subgraph "Continuous Environments"
        MOUNTAIN["MountainCarContinuous-v0"]
        PENDULUM["Pendulum-v0"]
    end
    
    subgraph "Algorithm Compatibility"
        POLICY_METHODS["Policy Gradient Methods"]
        VALUE_METHODS["Value-Based Methods"]
        ACTOR_CRITIC["Actor-Critic Methods"]
    end
    
    CONTINUOUS --> MOUNTAIN
    CONTINUOUS --> PENDULUM
    
    MOUNTAIN --> POLICY_METHODS
    PENDULUM --> POLICY_METHODS
    MOUNTAIN --> ACTOR_CRITIC
    PENDULUM --> ACTOR_CRITIC
    
    POLICY_METHODS --> VPG_ALG["vpg.learn()"]
    POLICY_METHODS --> PPO_ALG["pposgd_simple.learn()"]
    ACTOR_CRITIC --> DDPG_ALG["training.train()"]
```

Sources: [tutorial14/code/train_vpg.py:8](), [tutorial14/code/train_ppo1.py:8](), [tutorial12/code/train_pendulum_pg.py:5]()

### Environment Configuration

**Default Environment Settings**
- Most scripts default to `MountainCarContinuous-v0`
- Default timesteps: 10,000 (configurable via `--num_timesteps`)
- Environment creation: [tutorial14/code/train_ppo1.py:12]()

**Environment Validation**
Some scripts include environment validation for continuous spaces:
- Observation space check: [tutorial14/code/train_deepqnaf.py:18-19]()
- Action space check: [tutorial14/code/train_deepqnaf.py:20-21]()

**Environment Wrapping**
PPO2 uses vectorized and normalized environments:
- Vectorization: [tutorial14/code/train_ppo2.py:31]()
- Normalization: [tutorial14/code/train_ppo2.py:32]()
- Monitoring: [tutorial14/code/train_ppo2.py:27]()

## Evaluation and Benchmarking

The repository provides comprehensive evaluation and benchmarking tools to assess algorithm performance and compare different approaches.

### Evaluation Scripts

**Model Loading and Evaluation**
The `enjoy_*` scripts demonstrate trained model evaluation:
- Model restoration: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:20]()
- Policy definition: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:8-10]()
- Evaluation loop: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:24-31]()

**Random Baseline Testing**
Simple random policy evaluation for comparison:
- Random action sampling: [tutorial11/code/random_pendulum.py:9]()
- Episode reward tracking: [tutorial11/code/random_pendulum.py:6,11]()

### Benchmark Infrastructure

```mermaid
graph TD
    subgraph "Benchmark Execution"
        BENCH_SCRIPT["benchmark_*.sh"]
        ENV_VAR["ENVIRONMENT variable"]
        TIME_VAR["TIMESTEPS variable"]
        ALGO_LIST["Algorithm list"]
    end
    
    subgraph "Supported Algorithms"
        PPO1_BENCH["train_ppo1.py"]
        VPG_BENCH["train_vpg.py"]
        PPO2_BENCH["train_ppo2.py"]
        TRPO_BENCH["train_trpo.py"]
        DDPG_BENCH["train_ddpg.py"]
    end
    
    subgraph "Benchmark Environments"
        MOUNTAIN_BENCH["MountainCarContinuous-v0"]
        PENDULUM_BENCH["Pendulum-v0"]
    end
    
    BENCH_SCRIPT --> ENV_VAR
    BENCH_SCRIPT --> TIME_VAR
    BENCH_SCRIPT --> ALGO_LIST
    
    ALGO_LIST --> PPO1_BENCH
    ALGO_LIST --> VPG_BENCH
    ALGO_LIST --> PPO2_BENCH
    ALGO_LIST --> TRPO_BENCH
    ALGO_LIST --> DDPG_BENCH
    
    ENV_VAR --> MOUNTAIN_BENCH
    ENV_VAR --> PENDULUM_BENCH
```

Sources: [tutorial14/code/benchmark_mountaincar.sh:1-15](), [tutorial14/code/benchmark_pendulum.sh:1-15]()

### Benchmark Configuration

**Mountain Car Benchmark**
- Environment: `MountainCarContinuous-v0`
- Timesteps: 100,000
- Algorithms: PPO1, VPG, PPO2, TRPO, DDPG
- Execution: [tutorial14/code/benchmark_mountaincar.sh:4-14]()

**Pendulum Benchmark** 
- Environment: `Pendulum-v0`
- Timesteps: 100,000
- Same algorithm suite as Mountain Car
- Execution: [tutorial14/code/benchmark_pendulum.sh:4-14]()

### Performance Monitoring

**Logging Integration**
- Tensorboard logging enabled by default
- Logger configuration: [tutorial14/code/train_ppo2.py:26]()
- Benchmark monitoring: [tutorial14/code/train_ppo2.py:27]()

**Model Checkpointing**
- Automatic model saving during training
- Checkpoint naming: [tutorial14/code/train_ppo1.py:33]()
- Output directory specification: [tutorial14/code/train_ddpg.py:141]()

## Running Experiments

### Basic Training

To train a single algorithm:
```bash
python3 train_ppo1.py --environment MountainCarContinuous-v0 --num_timesteps 10000
```

### Benchmarking Multiple Algorithms

To run comprehensive benchmarks:
```bash
./benchmark_mountaincar.sh  # For Mountain Car environment
./benchmark_pendulum.sh     # For Pendulum environment
```

### Evaluation

To evaluate a trained model:
```bash
python3 enjoy_mountaincar_continuous_ppo1.py
```

The evaluation scripts automatically load saved models and run episodes with rendering enabled for visual assessment.

Sources: [tutorial14/code/benchmark_mountaincar.sh:6-14](), [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:24-31]()

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py](tutorial11/code/enjoy_mountaincar_continuous_ppo1.py)
- [tutorial11/code/random_pendulum.py](tutorial11/code/random_pendulum.py)
- [tutorial11/code/train_mountaincar_continuous_ppo1.py](tutorial11/code/train_mountaincar_continuous_ppo1.py)
- [tutorial12/code/train_pendulum_pg.py](tutorial12/code/train_pendulum_pg.py)
- [tutorial14/code/benchmark_mountaincar.sh](tutorial14/code/benchmark_mountaincar.sh)
- [tutorial14/code/benchmark_pendulum.sh](tutorial14/code/benchmark_pendulum.sh)
- [tutorial14/code/train_ddpg.py](tutorial14/code/train_ddpg.py)
- [tutorial14/code/train_deepqnaf.py](tutorial14/code/train_deepqnaf.py)
- [tutorial14/code/train_ppo1.py](tutorial14/code/train_ppo1.py)
- [tutorial14/code/train_ppo2.py](tutorial14/code/train_ppo2.py)
- [tutorial14/code/train_trpo.py](tutorial14/code/train_trpo.py)
- [tutorial14/code/train_vpg.py](tutorial14/code/train_vpg.py)

</details>



This document covers the collection of training scripts that implement various reinforcement learning algorithms using the OpenAI Baselines library. These scripts provide standardized interfaces for training RL agents across different environments and algorithms, with configurable hyperparameters and consistent logging mechanisms.

For information about the specific algorithms implemented in these scripts, see [Core Algorithms](#2). For details about the environments used with these scripts, see [Environments](#4.2). For evaluation and testing of trained models, see [Evaluation and Benchmarking](#4.3).

## Overview of Training Scripts

The repository contains multiple training scripts organized by algorithm type, each providing a command-line interface for training RL agents. All scripts follow a consistent pattern of argument parsing, environment setup, algorithm configuration, and training execution.

```mermaid
graph TB
    subgraph "Policy Gradient Scripts"
        train_vpg["train_vpg.py<br/>Vanilla Policy Gradient"]
        train_ppo1["train_ppo1.py<br/>PPO Version 1"]
        train_ppo2["train_ppo2.py<br/>PPO Version 2"]
        train_trpo["train_trpo.py<br/>Trust Region Policy Optimization"]
    end
    
    subgraph "Actor-Critic Scripts"
        train_ddpg["train_ddpg.py<br/>Deep Deterministic Policy Gradient"]
        train_deepqnaf["train_deepqnaf.py<br/>Deep Q-Network with NAF"]
    end
    
    subgraph "Specialized Scripts"
        train_pendulum_pg["train_pendulum_pg.py<br/>PG for Pendulum Environment"]
        train_mountaincar_ppo1["train_mountaincar_continuous_ppo1.py<br/>PPO1 for MountainCar"]
    end
    
    subgraph "Baselines Library"
        vpg_module["baselines.vpg"]
        ppo1_module["baselines.ppo1"]
        ppo2_module["baselines.ppo2"]
        ddpg_module["baselines.ddpg"]
        trpo_module["baselines.trpo_mpi"]
        deepqnaf_module["baselines.deepqnaf"]
    end
    
    train_vpg --> vpg_module
    train_ppo1 --> ppo1_module
    train_ppo2 --> ppo2_module
    train_trpo --> trpo_module
    train_ddpg --> ddpg_module
    train_deepqnaf --> deepqnaf_module
```

Sources: [tutorial14/code/train_vpg.py:1-38](), [tutorial14/code/train_ppo1.py:1-38](), [tutorial14/code/train_ppo2.py:1-43](), [tutorial14/code/train_ddpg.py:1-148](), [tutorial14/code/train_trpo.py:1-47](), [tutorial14/code/train_deepqnaf.py:1-39]()

## Common Script Structure

All training scripts follow a standardized structure that promotes consistency and ease of use across different algorithms.

### Command-Line Interface Pattern

Each script implements argument parsing using `argparse.ArgumentParser()` with standard parameters:

| Parameter | Purpose | Default Values |
|-----------|---------|----------------|
| `--environment` | Target environment name | `'MountainCarContinuous-v0'` |
| `--num_timesteps` | Training duration | `10000` - `100000` |
| `--seed` | Random seed for reproducibility | `0` |

```mermaid
graph LR
    subgraph "Script Execution Flow"
        parse_args["ArgumentParser()<br/>Parse Command Line"]
        create_env["gym.make(environment)<br/>Environment Creation"]
        setup_algo["Algorithm Setup<br/>Policy/Value Networks"]
        train_loop["Training Loop<br/>learn() function"]
        save_output["Model & Log Output<br/>/tmp/experiments/"]
    end
    
    parse_args --> create_env
    create_env --> setup_algo
    setup_algo --> train_loop
    train_loop --> save_output
```

Sources: [tutorial14/code/train_vpg.py:6-10](), [tutorial14/code/train_ppo1.py:6-10](), [tutorial14/code/train_ddpg.py:17-46]()

### TensorFlow Session Management

Scripts handle TensorFlow sessions in two main patterns:

**Pattern 1: Explicit Session Context**
```python
with tf.Session() as sess:
    sess.run(tf.initialize_all_variables())
    # Training code
```

**Pattern 2: Graph-Scoped Sessions**
```python
g = tf.Graph()
with g.as_default():
    # Algorithm setup and training
```

Sources: [tutorial14/code/train_vpg.py:19-25](), [tutorial14/code/train_ppo1.py:14-34]()

## Algorithm-Specific Training Scripts

### Vanilla Policy Gradient (VPG)

The `train_vpg.py` script implements policy gradient methods using the `baselines.vpg` module:

- Creates `PolicyEstimator` and `ValueEstimator` instances
- Uses `vpg.learn()` function for training
- Supports continuous action spaces
- Default learning rates: policy (0.001), value (0.1)

Key components: `vpg.PolicyEstimator`, `vpg.ValueEstimator`, `vpg.learn`

Sources: [tutorial14/code/train_vpg.py:16-25](), [tutorial12/code/train_pendulum_pg.py:10-23]()

### Proximal Policy Optimization

**PPO1 Implementation** (`train_ppo1.py`):
- Uses `mlp_policy.MlpPolicy` with configurable hidden layers
- Calls `pposgd_simple.learn()` for training
- Default configuration: 64 hidden units, 2 layers
- Timesteps per batch: 2048

**PPO2 Implementation** (`train_ppo2.py`):
- Utilizes vectorized environments via `DummyVecEnv`
- Implements `VecNormalize` for observation normalization
- Uses `ppo2.learn()` with minibatch training
- Default minibatches: 32, steps: 2048

Key components: `MlpPolicy`, `pposgd_simple.learn`, `ppo2.learn`, `VecNormalize`

Sources: [tutorial14/code/train_ppo1.py:17-34](), [tutorial14/code/train_ppo2.py:24-42]()

### Deep Deterministic Policy Gradient (DDPG)

The `train_ddpg.py` script provides the most comprehensive configuration options:

- Implements `Actor` and `Critic` networks
- Configures `Memory` for experience replay
- Supports multiple noise types: Ornstein-Uhlenbeck, normal, adaptive parameter
- Uses MPI for distributed training
- Extensive hyperparameter configuration

Key components: `Actor`, `Critic`, `Memory`, `training.train`, noise classes

Sources: [tutorial14/code/train_ddpg.py:93-141]()

### Trust Region Policy Optimization (TRPO)

The `train_trpo.py` script uses MPI-based distributed training:

- Implements `MlpPolicy` for policy networks
- Uses `trpo_mpi.learn()` for distributed learning
- Configures conjugate gradient parameters
- Default batch size: 1024 timesteps

Key components: `MlpPolicy`, `trpo_mpi.learn`, MPI communication

Sources: [tutorial14/code/train_trpo.py:32-46]()

## Configuration and Hyperparameters

### Standard Hyperparameters

| Algorithm | Learning Rate | Batch Size | Discount Factor | Other Key Parameters |
|-----------|---------------|------------|-----------------|---------------------|
| VPG | Policy: 0.001, Value: 0.1 | Variable | 0.95-0.98 | - |
| PPO1 | 3e-4 | 2048 | 0.99 | clip_param: 0.2, lam: 0.95 |
| PPO2 | 3e-4 | 2048/32 minibatches | 0.99 | cliprange: 0.2 |
| DDPG | Actor: 1e-4, Critic: 1e-3 | 64 | 0.99 | Memory: 1e6 |
| TRPO | Adaptive | 1024 | 0.99 | max_kl: 0.01 |

### Output Directory Structure

All scripts save outputs to `/tmp/experiments/{environment}/{algorithm}/`:

```mermaid
graph TD
    base["/tmp/experiments/"]
    env_dir["/{environment}/"]
    algo_dirs["Algorithm Directories"]
    
    base --> env_dir
    env_dir --> vpg_dir["/VPG/"]
    env_dir --> ppo1_dir["/PPO1/"]
    env_dir --> ppo2_dir["/PPO2/"]
    env_dir --> ddpg_dir["/DDPG/"]
    env_dir --> trpo_dir["/TRPO/"]
    
    vpg_dir --> logs["Training Logs"]
    ppo1_dir --> models["Saved Models"]
    ppo2_dir --> tensorboard["TensorBoard Files"]
```

Sources: [tutorial14/code/train_vpg.py:25](), [tutorial14/code/train_ppo1.py:34](), [tutorial14/code/train_ddpg.py:58]()

## Benchmarking Scripts

The repository includes shell scripts for systematic algorithm comparison:

### benchmark_mountaincar.sh

Executes all algorithms on `MountainCarContinuous-v0` with 100,000 timesteps:
- PPO1, VPG, PPO2, TRPO, DDPG training sequences
- Standardized timestep count for fair comparison
- Sequential execution pattern

### benchmark_pendulum.sh

Similar structure for `Pendulum-v0` environment testing.

Key pattern:
```bash
TIMESTEPS=100000
ENVIRONMENT="MountainCarContinuous-v0"
python3 train_{algorithm}.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
```

Sources: [tutorial14/code/benchmark_mountaincar.sh:1-15](), [tutorial14/code/benchmark_pendulum.sh:1-15]()

## Usage Examples

### Basic Training Command
```bash
python3 train_ppo1.py --environment MountainCarContinuous-v0 --num_timesteps 50000
```

### Custom Environment Training
```bash
python3 train_ddpg.py --environment Pendulum-v0 --num_timesteps 100000 --seed 42
```

### Benchmark Execution
```bash
./benchmark_mountaincar.sh
```

The scripts automatically handle TensorFlow graph management, logging setup, and model persistence, providing a consistent interface across all implemented algorithms.

Sources: [tutorial14/code/train_vpg.py:1-38](), [tutorial14/code/train_ppo1.py:1-38](), [tutorial14/code/benchmark_mountaincar.sh:1-15]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/rl_qlearning_1.gif](img/rl_qlearning_1.gif)
- [img/rl_qlearning_2.gif](img/rl_qlearning_2.gif)
- [tutorial1/cellular.py](tutorial1/cellular.py)
- [tutorial1/qlearn.py](tutorial1/qlearn.py)
- [tutorial7/README.md](tutorial7/README.md)
- [tutorial8/README.md](tutorial8/README.md)
- [tutorial8/gym/breakout/breakout.py](tutorial8/gym/breakout/breakout.py)
- [tutorial8/gym/breakout/breakout_random.py](tutorial8/gym/breakout/breakout_random.py)
- [tutorial8/gym/doom/doom.py](tutorial8/gym/doom/doom.py)
- [tutorial8/gym/doom/doom_random.py](tutorial8/gym/doom/doom_random.py)
- [tutorial8/imgs/doom_random.gif](tutorial8/imgs/doom_random.gif)
- [worlds/barrier2.txt](worlds/barrier2.txt)
- [worlds/waco.txt](worlds/waco.txt)

</details>



This document covers the different reinforcement learning environments used throughout the tutorial system, ranging from simple cellular grid worlds to complex robotics simulations. These environments provide the testing grounds where RL algorithms learn and demonstrate their capabilities.

For information about the specific RL algorithms that interact with these environments, see [Core Algorithms](#2). For details on how to run training scripts with these environments, see [Training Scripts](#4.1).

## Environment Architecture Overview

The repository implements a hierarchical environment system that progresses from simple tabular learning environments to sophisticated neural network training platforms.

```mermaid
graph TB
    subgraph "Environment Categories"
        CELLULAR["Cellular World Environments<br/>tutorial1/cellular.py"]
        GYM["OpenAI Gym Environments<br/>Standard RL Benchmark"]
        ROBOTICS["ROS/Gazebo Environments<br/>tutorial7 Integration"]
    end
    
    subgraph "Cellular Components"
        WORLD["World Class<br/>Grid Management"]
        CELL["Cell Class<br/>Grid Position"]
        AGENT["Agent Class<br/>Learning Entity"]
        WORLDFILES["World Definition Files<br/>worlds/*.txt"]
    end
    
    subgraph "Gym Integration"
        CARTPOLE["CartPole-v0<br/>Discrete Control"]
        ATARI["Atari Games<br/>DoomBasic-v0, Breakout-v0"]
        CONTINUOUS["Continuous Control<br/>Pendulum-v0, MountainCar"]
    end
    
    subgraph "Robotics Stack"
        GAZEBO["Gazebo Simulator<br/>3D Physics Engine"]
        ROS["ROS Integration<br/>Robot Communication"]
        TURTLEBOT["Robot Environments<br/>GazeboCircuit2TurtlebotLidar-v0"]
    end
    
    CELLULAR --> WORLD
    CELLULAR --> CELL
    CELLULAR --> AGENT
    WORLD --> WORLDFILES
    
    GYM --> CARTPOLE
    GYM --> ATARI
    GYM --> CONTINUOUS
    
    ROBOTICS --> GAZEBO
    ROBOTICS --> ROS
    ROBOTICS --> TURTLEBOT
```

Sources: [tutorial1/cellular.py:1-645](), [tutorial7/README.md:1-192](), [tutorial8/gym/doom/doom_random.py:1-55]()

## Cellular World Environments

Cellular worlds provide discrete grid-based environments ideal for learning basic RL concepts with tabular methods. The `World` class manages a 2D grid where `Agent` objects move between `Cell` positions.

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| World Management | `World` | Grid creation, agent placement, simulation loop |
| Grid Positions | `Cell` | Individual grid locations with properties |
| Learning Entities | `Agent` | Movable entities that learn and take actions |
| Display System | `Display` | Visualization (Pygame/Tkinter/Dummy) |

### World Class Interface

The `World` class provides the fundamental environment interface:

```mermaid
graph LR
    subgraph "World Class Methods"
        INIT["__init__()<br/>Grid Initialization"]
        RESET["reset()<br/>Environment Reset"]
        UPDATE["update()<br/>Simulation Step"]
        ADDAGENT["addAgent()<br/>Agent Placement"]
    end
    
    subgraph "Agent Movement API"
        GOFORWARD["goForward()<br/>Move Ahead"]
        TURN["turn(amount)<br/>Change Direction"]
        GETAHEAD["getCellAhead()<br/>Look Forward"]
    end
    
    subgraph "World Files"
        WACO["worlds/waco.txt<br/>Maze Environment"]
        BARRIER["worlds/barrier2.txt<br/>Simple Barrier"]
    end
    
    INIT --> RESET
    RESET --> UPDATE
    UPDATE --> ADDAGENT
    
    GOFORWARD --> TURN
    TURN --> GETAHEAD
    
    WACO --> INIT
    BARRIER --> INIT
```

Sources: [tutorial1/cellular.py:94-264](), [worlds/waco.txt:1-12](), [worlds/barrier2.txt:1-6]()

### Agent Navigation System

Agents use a direction-based movement system supporting 4, 6, or 8-directional movement:

- **Direction Management**: `turn()`, `turnLeft()`, `turnRight()`, `turnAround()` methods
- **Movement Actions**: `goForward()`, `goBackward()`, `goInDirection()` methods  
- **Perception**: `getCellAhead()`, `getCellOnLeft()`, `getCellOnRight()` methods
- **Pathfinding**: `goTowards()` method for target-directed movement

Sources: [tutorial1/cellular.py:19-93]()

## OpenAI Gym Environments

The repository integrates with OpenAI Gym to provide standardized RL environments with consistent `make()`, `step()`, `reset()`, and `render()` interfaces.

### Discrete Control Environments

**CartPole-v0**: Classic pole balancing task with discrete action space (left/right actions).

**Atari Games**: Complex visual environments requiring deep learning approaches:
- `DoomBasic-v0`: First-person shooter with 43-dimensional binary action space
- `Breakout-v0`: Classic Atari breakout game

### Action Space Mapping

```mermaid
graph TB
    subgraph "Doom Action Mapping"
        ATTACK["action_attack[0] = True<br/>Attack Action"]
        RIGHT["action_right[10] = True<br/>Move Right"]
        LEFT["action_left[11] = True<br/>Move Left"]
        ACTIONS["actions = [attack, left, right]<br/>Action List"]
    end
    
    subgraph "Gym Interface"
        MAKE["gym.make('ppaquette/DoomBasic-v0')<br/>Environment Creation"]
        STEP["env.step(action)<br/>Action Execution"]
        RESET["env.reset()<br/>Episode Reset"]
        RENDER["env.render()<br/>Display Update"]
    end
    
    ATTACK --> ACTIONS
    RIGHT --> ACTIONS  
    LEFT --> ACTIONS
    ACTIONS --> STEP
    
    MAKE --> STEP
    STEP --> RESET
    RESET --> RENDER
```

Sources: [tutorial8/gym/doom/doom_random.py:27-44](), [tutorial8/gym/breakout/breakout_random.py:12-44]()

### Environment Observation Spaces

| Environment | Observation Space | Action Space | Complexity |
|-------------|------------------|--------------|------------|
| CartPole-v0 | Box(4,) | Discrete(2) | Low |
| DoomBasic-v0 | Box(480, 640, 3) | MultiDiscrete(43) | High |
| Breakout-v0 | Box(210, 160, 3) | Discrete(4) | High |

Sources: [tutorial8/README.md:8-36]()

## ROS/Gazebo Robotics Environments

The robotics integration extends OpenAI Gym to real-world robotic applications through ROS (Robot Operating System) and Gazebo physics simulation.

### Architecture Integration

```mermaid
graph LR
    subgraph "OpenAI Gym Layer"
        GYMAPI["gym.make()<br/>Environment Creation"]
        STEP["env.step(action)<br/>Action Interface"]
        OBS["observation, reward, done, info<br/>Standard Returns"]
    end
    
    subgraph "ROS Communication Layer" 
        TOPICS["ROS Topics<br/>Sensor Data"]
        SERVICES["ROS Services<br/>Action Commands"]
        NODES["ROS Nodes<br/>Processing Units"]
    end
    
    subgraph "Gazebo Simulation"
        PHYSICS["Physics Engine<br/>Real-world Dynamics"]
        SENSORS["Simulated Sensors<br/>LIDAR, Camera"]
        ROBOTS["Robot Models<br/>Turtlebot, Erle-Copter"]
    end
    
    GYMAPI --> STEP
    STEP --> OBS
    OBS --> TOPICS
    TOPICS --> SERVICES
    SERVICES --> NODES
    NODES --> PHYSICS
    PHYSICS --> SENSORS
    SENSORS --> ROBOTS
```

Sources: [tutorial7/README.md:13-32]()

### Supported Robot Platforms

The system has been validated with multiple robot platforms:

- **Turtlebot**: Ground-based mobile robot for navigation tasks
- **Erle-Copter**: Quadcopter drone for aerial missions  
- **Erle-Rover**: Ground vehicle for outdoor environments

### Turtlebot LIDAR Environment

The `GazeboCircuit2TurtlebotLidar-v0` environment demonstrates obstacle avoidance using LIDAR sensor data:

```python
# Environment initialization from tutorial7
env = gym.make('GazeboCircuit2TurtlebotLidar-v0')
qlearn = QLearn(actions=range(env.action_space.n), alpha=0.2, gamma=0.8, epsilon=0.9)

# Training loop structure
observation = env.reset()
state = ''.join(map(str, observation))
action = qlearn.chooseAction(state)
observation, reward, done, info = env.step(action)
```

Sources: [tutorial7/README.md:106-134]()

## Environment Interface Patterns

All environments in the repository follow consistent interface patterns that enable algorithm portability across different domains.

### Standard Gym Interface

```mermaid
graph TD
    subgraph "Environment Lifecycle"
        CREATE["env = gym.make('env-name')<br/>Environment Creation"]
        RESET["observation = env.reset()<br/>Episode Initialization"]
        LOOP["Training Loop<br/>Action-Observation Cycle"]
        STEP["obs, reward, done, info = env.step(action)<br/>State Transition"]
        CHECK["if done:<br/>Episode Termination Check"]
    end
    
    CREATE --> RESET
    RESET --> LOOP
    LOOP --> STEP
    STEP --> CHECK
    CHECK --> RESET
    CHECK --> LOOP
```

### State Representation Conversion

Different environments require different state preprocessing approaches:

| Environment Type | State Processing | Example |
|------------------|------------------|---------|
| Cellular | String concatenation | `''.join(map(str, observation))` |
| Continuous | Direct numpy arrays | `observation` as vector |
| Visual | Image preprocessing | RGB arrays for neural networks |

Sources: [tutorial7/README.md:126-139](), [tutorial1/qlearn.py:64-84]()

## Environment Selection Guide

### For Learning Basic RL Concepts

**Cellular Worlds** are optimal for:
- Understanding Q-learning fundamentals
- Visualizing state-action value functions
- Testing tabular methods
- Algorithm comparison (Q-learning vs SARSA)

### For Deep Reinforcement Learning

**OpenAI Gym Environments** provide:
- Standardized benchmarks for algorithm comparison
- Visual complexity requiring neural networks
- Continuous control challenges
- Well-documented baseline performance metrics

### For Real-World Applications

**ROS/Gazebo Integration** enables:
- Robotics research and development
- Transfer from simulation to hardware
- Multi-sensor fusion challenges
- Real-world deployment validation

Sources: [tutorial7/README.md:177-179](), [tutorial1/cellular.py:1-20](), [tutorial8/README.md:1-58]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial12/code/train_pendulum_pg.py](tutorial12/code/train_pendulum_pg.py)
- [tutorial14/README.md](tutorial14/README.md)
- [tutorial14/code/benchmark_mountaincar.sh](tutorial14/code/benchmark_mountaincar.sh)
- [tutorial14/code/benchmark_pendulum.sh](tutorial14/code/benchmark_pendulum.sh)
- [tutorial14/code/train_ddpg.py](tutorial14/code/train_ddpg.py)
- [tutorial14/code/train_deepqnaf.py](tutorial14/code/train_deepqnaf.py)
- [tutorial14/code/train_ppo1.py](tutorial14/code/train_ppo1.py)
- [tutorial14/code/train_ppo2.py](tutorial14/code/train_ppo2.py)
- [tutorial14/code/train_trpo.py](tutorial14/code/train_trpo.py)
- [tutorial14/code/train_vpg.py](tutorial14/code/train_vpg.py)
- [tutorial14/imgs/mountain.png](tutorial14/imgs/mountain.png)
- [tutorial14/imgs/pendulum.png](tutorial14/imgs/pendulum.png)

</details>



This document covers the systematic evaluation and benchmarking framework implemented in tutorial 14, which provides standardized methods for comparing the performance of different reinforcement learning algorithms across multiple environments. The benchmarking system enables objective assessment of algorithm effectiveness through consistent training protocols, standardized environments, and comprehensive logging.

For information about individual training script implementation details, see [Training Scripts](#4.1). For environment-specific configurations, see [Environments](#4.2).

## Benchmarking Framework Overview

The benchmarking system provides a comprehensive framework for evaluating multiple RL algorithms on standardized environments with consistent hyperparameters and evaluation metrics.

```mermaid
graph TB
    subgraph "Benchmark Environments"
        MountainCar["MountainCarContinuous-v0"]
        Pendulum["Pendulum-v0"]
    end
    
    subgraph "Algorithm Training Scripts"
        VPG["train_vpg.py"]
        PPO1["train_ppo1.py"]
        PPO2["train_ppo2.py"]
        TRPO["train_trpo.py"]
        DDPG["train_ddpg.py"]
        QNAF["train_deepqnaf.py"]
    end
    
    subgraph "Benchmark Execution"
        MountainScript["benchmark_mountaincar.sh"]
        PendulumScript["benchmark_pendulum.sh"]
    end
    
    subgraph "Output & Logging"
        Logs["TensorBoard Logs"]
        Models["Saved Models"]
        Results["Performance Metrics"]
    end
    
    MountainScript --> MountainCar
    PendulumScript --> Pendulum
    
    MountainScript --> VPG
    MountainScript --> PPO1
    MountainScript --> PPO2
    MountainScript --> TRPO
    MountainScript --> DDPG
    
    PendulumScript --> VPG
    PendulumScript --> PPO1
    PendulumScript --> PPO2
    PendulumScript --> TRPO
    PendulumScript --> DDPG
    
    VPG --> Logs
    PPO1 --> Logs
    PPO2 --> Logs
    TRPO --> Logs
    DDPG --> Logs
    QNAF --> Logs
    
    Logs --> Results
    Models --> Results
```

Sources: [tutorial14/README.md:1-12](), [tutorial14/code/benchmark_mountaincar.sh:1-15](), [tutorial14/code/benchmark_pendulum.sh:1-15]()

## Benchmark Environments

The benchmarking framework focuses on two primary continuous control environments that provide different learning challenges:

| Environment | Action Space | Observation Space | Primary Challenge |
|-------------|--------------|-------------------|-------------------|
| `MountainCarContinuous-v0` | Continuous 1D | Box(2,) | Sparse rewards, momentum dynamics |
| `Pendulum-v0` | Continuous 1D | Box(3,) | Dense rewards, rotational dynamics |

These environments are selected to test algorithms across different reward structures and physical dynamics, providing comprehensive evaluation scenarios.

Sources: [tutorial14/README.md:3-9](), [tutorial14/code/train_vpg.py:8](), [tutorial14/code/train_ppo1.py:8]()

## Algorithm Training Scripts

The benchmarking system includes standardized training scripts for major RL algorithm families, each configured with appropriate hyperparameters for fair comparison.

```mermaid
graph LR
    subgraph "Policy Gradient Methods"
        VPGScript["train_vpg.py"]
        PPO1Script["train_ppo1.py"]
        PPO2Script["train_ppo2.py"]
        TRPOScript["train_trpo.py"]
    end
    
    subgraph "Actor-Critic Methods"
        DDPGScript["train_ddpg.py"]
        QNAFScript["train_deepqnaf.py"]
    end
    
    subgraph "Common Configuration"
        Args["--environment<br/>--num_timesteps<br/>--seed"]
        Logging["TensorBoard Logging<br/>Model Saving<br/>Performance Metrics"]
    end
    
    VPGScript --> Args
    PPO1Script --> Args
    PPO2Script --> Args
    TRPOScript --> Args
    DDPGScript --> Args
    QNAFScript --> Args
    
    VPGScript --> Logging
    PPO1Script --> Logging
    PPO2Script --> Logging
    TRPOScript --> Logging
    DDPGScript --> Logging
    QNAFScript --> Logging
```

### Training Script Specifications

#### Vanilla Policy Gradient (VPG)
- **Script**: `train_vpg.py`
- **Implementation**: Uses `baselines.vpg` with `PolicyEstimator` and `ValueEstimator`
- **Key Parameters**: Learning rates 0.001 (policy), 0.1 (value), discount factor 0.98
- **Output Directory**: `/tmp/experiments/{environment}/VPG/`

#### Proximal Policy Optimization (PPO1)
- **Script**: `train_ppo1.py`
- **Implementation**: Uses `baselines.ppo1.pposgd_simple` with `MlpPolicy`
- **Key Parameters**: Clip param 0.2, timesteps per batch 2048, 10 optimization epochs
- **Network Architecture**: 64 hidden units, 2 layers

#### Proximal Policy Optimization (PPO2)
- **Script**: `train_ppo2.py`
- **Implementation**: Uses `baselines.ppo2` with vectorized environments
- **Key Parameters**: 2048 steps, 32 minibatches, learning rate 3e-4
- **Features**: Environment normalization via `VecNormalize`

#### Trust Region Policy Optimization (TRPO)
- **Script**: `train_trpo.py`
- **Implementation**: Uses `baselines.trpo_mpi` with MPI parallelization
- **Key Parameters**: Max KL 0.01, timesteps per batch 1024, CG iterations 10
- **Network Architecture**: 32 hidden units, 2 layers

#### Deep Deterministic Policy Gradient (DDPG)
- **Script**: `train_ddpg.py`
- **Implementation**: Uses `baselines.ddpg.training` with `Actor` and `Critic` models
- **Key Parameters**: Actor LR 1e-4, Critic LR 1e-3, Ornstein-Uhlenbeck noise
- **Memory**: Replay buffer with 1M capacity

Sources: [tutorial14/code/train_vpg.py:16-25](), [tutorial14/code/train_ppo1.py:17-34](), [tutorial14/code/train_ppo2.py:36-42](), [tutorial14/code/train_trpo.py:32-46](), [tutorial14/code/train_ddpg.py:93-141]()

## Benchmark Execution Workflow

The benchmarking process follows a standardized execution pattern that ensures consistent evaluation across all algorithms.

```mermaid
sequenceDiagram
    participant User
    participant BenchScript as "benchmark_*.sh"
    participant TrainScript as "train_*.py"
    participant Env as "Gym Environment"
    participant Logger as "TensorBoard Logger"
    participant FileSystem as "Output Directory"
    
    User->>BenchScript: Execute benchmark
    
    loop For each algorithm
        BenchScript->>TrainScript: python3 train_*.py --environment ENV --num_timesteps N
        TrainScript->>Env: gym.make(environment)
        TrainScript->>Logger: Configure logging directory
        
        loop Training episodes
            TrainScript->>Env: env.step(action)
            Env->>TrainScript: observation, reward, done
            TrainScript->>Logger: Log metrics
        end
        
        TrainScript->>FileSystem: Save model
        TrainScript->>FileSystem: Save final metrics
    end
```

### Benchmark Scripts

#### Mountain Car Benchmark
The `benchmark_mountaincar.sh` script executes a comprehensive comparison on the MountainCarContinuous-v0 environment:

```bash
TIMESTEPS=100000
ENVIRONMENT="MountainCarContinuous-v0"
# PPO1 benchmark
python3 train_ppo1.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
# VPG benchmark  
python3 train_vpg.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
# PPO2 benchmark
python3 train_ppo2.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
# TRPO benchmark
python3 train_trpo.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
# DDPG benchmark
python3 train_ddpg.py --environment $ENVIRONMENT --num_timesteps $TIMESTEPS
```

#### Pendulum Benchmark  
The `benchmark_pendulum.sh` script provides identical algorithm coverage for the Pendulum-v0 environment with the same structure and parameters.

Sources: [tutorial14/code/benchmark_mountaincar.sh:3-14](), [tutorial14/code/benchmark_pendulum.sh:3-14]()

## Evaluation Metrics and Logging

The benchmarking system implements comprehensive logging and evaluation metrics to enable detailed performance analysis.

### Logging Configuration

Each training script configures TensorBoard logging with algorithm-specific output directories:

```python
# Standard logging pattern across all training scripts
logger.configure("/tmp/experiments/"+str(args.environment)+"/ALGORITHM_NAME/")
env = bench.Monitor(env, logger.get_dir())
```

### Output Directory Structure

```
/tmp/experiments/
├── MountainCarContinuous-v0/
│   ├── VPG/
│   ├── PPO1/
│   ├── PPO2/
│   ├── TRPO/
│   └── DDPG/
└── Pendulum-v0/
    ├── VPG/
    ├── PPO1/
    ├── PPO2/
    ├── TRPO/
    └── DDPG/
```

### Performance Metrics

The benchmarking framework tracks several key performance indicators:

| Metric | Description | Source |
|--------|-------------|---------|
| Episode Reward | Cumulative reward per episode | `bench.Monitor` |
| Episode Length | Number of steps per episode | `bench.Monitor` |
| Training Progress | Learning curves over time | TensorBoard logs |
| Model Checkpoints | Saved policy parameters | Algorithm-specific saving |

Sources: [tutorial14/code/train_vpg.py:25](), [tutorial14/code/train_ppo1.py:34](), [tutorial14/code/train_ppo2.py:26-27](), [tutorial14/code/train_ddpg.py:58-59]()

## Hyperparameter Standardization

To ensure fair comparison, the benchmarking framework standardizes key hyperparameters across algorithms where applicable:

### Common Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_timesteps` | 100,000 | Total training duration |
| `seed` | 0 (default) | Reproducible results |
| `gamma` | 0.99 | Discount factor |

### Algorithm-Specific Configurations

**Policy Gradient Methods (VPG, PPO, TRPO)**:
- Network architecture: Multi-layer perceptron
- Hidden layers: 2
- Activation: Default (typically tanh)

**Actor-Critic Methods (DDPG)**:
- Separate actor and critic networks
- Experience replay buffer
- Target network updates
- Noise-based exploration

Sources: [tutorial14/code/train_vpg.py:7-10](), [tutorial14/code/train_ppo1.py:7-10](), [tutorial14/code/train_ddpg.py:17-46]()

## Performance Analysis Framework

The benchmarking results are visualized through comparative performance plots showing learning curves and final performance metrics across algorithms and environments. The system enables researchers to:

1. **Compare Convergence Rates**: Analyze how quickly different algorithms reach optimal performance
2. **Evaluate Sample Efficiency**: Assess which algorithms require fewer samples to achieve good performance  
3. **Assess Stability**: Monitor variance in performance across multiple runs
4. **Environment-Specific Analysis**: Understand which algorithms work best for specific types of control problems

The benchmark results demonstrate algorithm performance characteristics across the two evaluation environments, providing empirical evidence for algorithm selection in similar problem domains.

Sources: [tutorial14/README.md:3-11](), [tutorial14/imgs/mountain.png](), [tutorial14/imgs/pendulum.png]()

---

# Page: Robotics Integration

# Robotics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial7/README.md](tutorial7/README.md)
- [tutorial8/README.md](tutorial8/README.md)
- [tutorial8/imgs/doom_random.gif](tutorial8/imgs/doom_random.gif)

</details>



This document covers the integration of reinforcement learning algorithms with robotics hardware and simulation environments. The implementation combines OpenAI Gym with the Robot Operating System (ROS) and Gazebo simulator to enable RL training and evaluation on robotic platforms. For general RL algorithm implementations, see [Core Algorithms](#2). For tutorial-based learning approaches, see [Tutorials](#3).

## Architecture Overview

### System Architecture

The robotics integration follows a three-layer architecture that bridges the gap between RL algorithms and physical robots:

```mermaid
graph TB
    subgraph "OpenAI Gym Layer"
        GYM_ENV["gym.make('GazeboCircuit2TurtlebotLidar-v0')"]
        GYM_API["env.reset(), env.step(), env.monitor"]
        RL_AGENT["QLearn Agent"]
    end
    
    subgraph "ROS Integration Layer"
        ROS_TOPICS["ROS Topics"]
        ROS_SERVICES["ROS Services"]
        ROS_NODES["ROS Nodes"]
    end
    
    subgraph "Simulation/Hardware Layer"
        GAZEBO_SIM["Gazebo Simulator"]
        PHYSICS_ENGINE["Physics Engine"]
        ROBOT_MODELS["Robot Models"]
        HARDWARE["Physical Robots"]
    end
    
    GYM_ENV --> ROS_TOPICS
    GYM_API --> ROS_SERVICES
    RL_AGENT --> GYM_ENV
    
    ROS_TOPICS --> GAZEBO_SIM
    ROS_SERVICES --> GAZEBO_SIM
    ROS_NODES --> PHYSICS_ENGINE
    
    GAZEBO_SIM --> ROBOT_MODELS
    ROBOT_MODELS --> HARDWARE
```

Sources: [tutorial7/README.md:13-32]()

### Component Integration Flow

```mermaid
graph LR
    subgraph "RL Algorithm Space"
        QLEARN_CLASS["QLearn class"]
        QLEARN_METHODS["getQ(), learnQ(), chooseAction()"]
        STATE_ACTION["state, action, reward"]
    end
    
    subgraph "Gym Environment Space"
        ENV_MAKE["gym.make()"]
        ENV_RESET["env.reset()"]
        ENV_STEP["env.step(action)"]
        ENV_MONITOR["env.monitor"]
    end
    
    subgraph "ROS Communication Space"
        SENSOR_DATA["LIDAR data"]
        MOTOR_COMMANDS["Motor commands"]
        ROBOT_STATE["Robot state"]
    end
    
    subgraph "Gazebo Simulation Space"
        PHYSICS_SIM["Physics simulation"]
        SENSOR_SIM["Sensor simulation"]
        ROBOT_DYNAMICS["Robot dynamics"]
    end
    
    QLEARN_CLASS --> ENV_MAKE
    QLEARN_METHODS --> ENV_STEP
    STATE_ACTION --> ENV_RESET
    
    ENV_STEP --> SENSOR_DATA
    ENV_RESET --> ROBOT_STATE
    ENV_MONITOR --> MOTOR_COMMANDS
    
    SENSOR_DATA --> SENSOR_SIM
    MOTOR_COMMANDS --> PHYSICS_SIM
    ROBOT_STATE --> ROBOT_DYNAMICS
```

Sources: [tutorial7/README.md:47-101](), [tutorial7/README.md:105-155]()

## Core Components

### ROS Integration

The Robot Operating System provides the communication infrastructure between the Gym environment and the robotic simulation or hardware. Key components include:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Topics | Sensor data streaming | LIDAR observations, robot state |
| Services | Action execution | Motor commands, environment reset |
| Nodes | Process management | Gym wrapper nodes, robot controllers |

### Gazebo Simulator

Gazebo provides the physics simulation environment with the following capabilities:

- **Physics Engine**: Robust physics simulation for realistic robot dynamics
- **3D Rendering**: High-quality graphics for visual sensor simulation
- **Sensor Models**: LIDAR, camera, IMU sensor simulation
- **Robot Models**: Support for various robot platforms

### OpenAI Gym Wrapper

The Gym wrapper abstracts the ROS/Gazebo complexity into the standard Gym API:

- `gym.make('GazeboCircuit2TurtlebotLidar-v0')`: Environment initialization
- `env.reset()`: Environment and robot state reset
- `env.step(action)`: Action execution and observation retrieval
- `env.monitor`: Performance monitoring and logging

Sources: [tutorial7/README.md:22-32]()

## Supported Robot Platforms

### Hardware Platforms

The architecture has been validated with three robot platforms:

| Robot | Type | Capabilities |
|-------|------|-------------|
| **Erle-Copter** | Quadcopter | Aerial navigation, autopilot integration |
| **Erle-Rover** | Ground vehicle | Ground navigation, obstacle avoidance |
| **Turtlebot** | Mobile robot | Indoor navigation, LIDAR sensing |

### Environment Configurations

```mermaid
graph TB
    subgraph "Robot Environments"
        TURTLEBOT_ENV["GazeboCircuit2TurtlebotLidar-v0"]
        COPTER_ENV["Erle-Copter Environment"]
        ROVER_ENV["Erle-Rover Environment"]
    end
    
    subgraph "Sensor Configurations"
        LIDAR_SENSOR["LIDAR sensors"]
        CAMERA_SENSOR["Camera sensors"]
        IMU_SENSOR["IMU sensors"]
    end
    
    subgraph "Task Definitions"
        OBSTACLE_AVOID["Obstacle avoidance"]
        NAVIGATION["Navigation tasks"]
        LANDING["Landing tasks"]
    end
    
    TURTLEBOT_ENV --> LIDAR_SENSOR
    COPTER_ENV --> CAMERA_SENSOR
    ROVER_ENV --> IMU_SENSOR
    
    LIDAR_SENSOR --> OBSTACLE_AVOID
    CAMERA_SENSOR --> NAVIGATION
    IMU_SENSOR --> LANDING
```

Sources: [tutorial7/README.md:24-31](), [tutorial7/README.md:38-44]()

## Implementation Details

### QLearn Agent Implementation

The robotics integration uses a tabular Q-Learning implementation specifically designed for robotic control:

**Core Methods**:
- `getQ(state, action)`: Q-value retrieval with default initialization
- `learnQ(state, action, reward, value)`: Q-value updates using learning rate
- `chooseAction(state, return_q=False)`: Epsilon-greedy action selection
- `learn(state1, action1, reward, state2)`: Temporal difference learning

**Key Parameters**:
- `epsilon`: Exploration rate (0.9 initial, decayed to 0.05)
- `alpha`: Learning rate (0.2)
- `gamma`: Discount factor (0.8)

Sources: [tutorial7/README.md:47-101]()

### Environment Integration

The main training loop demonstrates the integration between RL algorithms and robotic environments:

```python
# Environment setup
env = gym.make('GazeboCircuit2TurtlebotLidar-v0')
qlearn = qlearn.QLearn(actions=range(env.action_space.n), alpha=0.2, gamma=0.8, epsilon=0.9)

# Training loop
for episode in range(total_episodes):
    observation = env.reset()
    state = ''.join(map(str, observation))
    
    for step in range(1500):
        action = qlearn.chooseAction(state)
        observation, reward, done, info = env.step(action)
        nextState = ''.join(map(str, observation))
        qlearn.learn(state, action, reward, nextState)
```

**State Representation**: LIDAR observations converted to string format for tabular Q-learning
**Action Space**: Discrete actions corresponding to robot movement commands
**Reward Structure**: Environment-specific rewards for task completion

Sources: [tutorial7/README.md:105-155]()

### Monitoring and Evaluation

The system includes comprehensive monitoring capabilities:

- `env.monitor.start(outdir, force=True, seed=None)`: Logging initialization
- `env.monitor.close()`: Performance data finalization
- Real-time plotting of learning curves and robot performance
- Comparative analysis between different RL algorithms

Sources: [tutorial7/README.md:108-109](), [tutorial7/README.md:152-153]()

## Performance Analysis

### Algorithm Comparison

The robotics integration enables direct comparison of RL algorithms on the same robotic tasks:

| Algorithm | Learning Speed | Risk Profile | Max Reward |
|-----------|---------------|-------------|------------|
| **Q-Learning** | Faster initial learning | Higher risk actions | ~2500 |
| **SARSA** | Smoother learning curve | Conservative behavior | ~3500 |

**Q-Learning Characteristics**:
- Faster policy learning with random exploration
- More aggressive actions near obstacles
- Off-policy learning advantages

**SARSA Characteristics**:
- On-policy learning with smoother behavior
- Better long-term performance
- More stable in risky environments

Sources: [tutorial7/README.md:169-179]()

### Training Results

The system provides visualization of training progress through:
- Cumulative reward tracking over episodes
- Learning curve analysis for algorithm comparison
- Real-time performance monitoring during robot operation

Key training parameters for successful learning:
- **Total episodes**: 10,000 for convergence
- **Episode length**: Maximum 1,500 steps
- **Epsilon decay**: 0.9986 per episode
- **Performance threshold**: Consistent rewards above baseline

Sources: [tutorial7/README.md:114-150](), [tutorial7/README.md:161-179]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial1/cellular.pyc](tutorial1/cellular.pyc)
- [tutorial1/qlearn_mod_random.pyc](tutorial1/qlearn_mod_random.pyc)
- [tutorial1/temp.ppm](tutorial1/temp.ppm)
- [tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg](tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg)
- [tutorial11/tex/13002125e23ccdf053bad55834ad7ef0.svg](tutorial11/tex/13002125e23ccdf053bad55834ad7ef0.svg)
- [tutorial11/tex/16862aac8de6ddad99cb3038bd6e07cc.svg](tutorial11/tex/16862aac8de6ddad99cb3038bd6e07cc.svg)
- [tutorial11/tex/23776aad854f2d33e83e4f4cad44e1b9.svg](tutorial11/tex/23776aad854f2d33e83e4f4cad44e1b9.svg)
- [tutorial11/tex/39522195af502cac4f9d3a41f3e0f2ca.svg](tutorial11/tex/39522195af502cac4f9d3a41f3e0f2ca.svg)
- [tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg](tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg)
- [tutorial11/tex/6cc7c111e4cb13cdefe9189eff1df02d.svg](tutorial11/tex/6cc7c111e4cb13cdefe9189eff1df02d.svg)
- [tutorial11/tex/8062ab43096502933fcef299185ecec3.svg](tutorial11/tex/8062ab43096502933fcef299185ecec3.svg)
- [tutorial11/tex/9789555e5d8fa5de21171cc40c86d2cd.svg](tutorial11/tex/9789555e5d8fa5de21171cc40c86d2cd.svg)
- [tutorial11/tex/c76990ee30392ab418de29891d278910.svg](tutorial11/tex/c76990ee30392ab418de29891d278910.svg)
- [tutorial12/tex/18b8346d537952cea47e65c1bf0f2b12.svg](tutorial12/tex/18b8346d537952cea47e65c1bf0f2b12.svg)
- [tutorial12/tex/278878512269e8ec072ffd7106474c1b.svg](tutorial12/tex/278878512269e8ec072ffd7106474c1b.svg)
- [tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg](tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg)
- [tutorial12/tex/7759cb428e2d3ec6006c12264042547c.svg](tutorial12/tex/7759cb428e2d3ec6006c12264042547c.svg)
- [tutorial12/tex/7a444da55d1ce5fffbe31d3b30422081.svg](tutorial12/tex/7a444da55d1ce5fffbe31d3b30422081.svg)
- [tutorial12/tex/a75d3f76675eb9c964afc4a6bc7c57b9.svg](tutorial12/tex/a75d3f76675eb9c964afc4a6bc7c57b9.svg)
- [tutorial12/tex/ab0ae96fa3c555e144140b7d738508a1.svg](tutorial12/tex/ab0ae96fa3c555e144140b7d738508a1.svg)
- [tutorial2/cellular.pyc](tutorial2/cellular.pyc)
- [tutorial2/qlearn.pyc](tutorial2/qlearn.pyc)
- [tutorial8/gym/doom/vizdoom.ini](tutorial8/gym/doom/vizdoom.ini)

</details>



This document provides detailed technical specifications, mathematical formulations, and implementation details for the reinforcement learning algorithms and systems in this repository. It covers the core mathematical foundations, algorithm implementations, environment interfaces, and training infrastructure.

For high-level algorithm overviews, see [Core Algorithms](#2). For practical implementation guidance, see [Implementation Guide](#4). For tutorial-based learning paths, see [Tutorials](#3).

## Mathematical Foundations

The repository implements several families of reinforcement learning algorithms with their core mathematical formulations.

### Value-Based Methods

**Q-Learning Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]
```

The Q-learning implementation uses temporal difference learning with the Bellman equation. The core update is implemented in the `learnQ` method of the `QLearn` class.

**SARSA Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ Q(s',a') - Q(s,a)]
```

### Policy-Based Methods

**Policy Gradient Theorem:**
```
∇θ J(πθ) = E[∇θ log πθ(at|st) Qπ(st,at)]
```

**Actor-Critic Update:**
```
δt = rt+1 + γV(st+1) - V(st)
∇θ log πθ(at|st) δt
```

Sources: [tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg](), [tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg](), [tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg]()

## Core Implementation Architecture

The repository follows a modular architecture with distinct components for algorithms, environments, and training infrastructure.

```mermaid
graph TB
    subgraph "Algorithm Layer"
        QLearn["QLearn"]
        PolicyGradient["VPG/REINFORCE"]
        ActorCritic["Actor-Critic"]
        DDPG["DDPG"]
    end
    
    subgraph "Environment Layer" 
        Cell["Cell"]
        Agent["Agent"]
        World["World"]
        GymEnv["OpenAI Gym"]
        ROSGazebo["ROS/Gazebo"]
    end
    
    subgraph "Training Infrastructure"
        TrainVPG["train_vpg.py"]
        TrainPPO["train_ppo1.py"]
        TrainDQN["train_cartpole_dqn.py"]
        EvalScripts["enjoy_*.py"]
    end
    
    QLearn --> World
    PolicyGradient --> GymEnv
    DDPG --> ROSGazebo
    TrainVPG --> PolicyGradient
    TrainPPO --> ActorCritic
    TrainDQN --> QLearn
```

Sources: [tutorial1/qlearn_mod_random.pyc](), [tutorial1/cellular.pyc](), [tutorial2/qlearn.pyc]()

## Algorithm Implementation Details

### Q-Learning Implementation

The `QLearn` class provides the core tabular Q-learning functionality:

```mermaid
classDiagram
    class QLearn {
        +dict q
        +float epsilon
        +float alpha  
        +float gamma
        +list actions
        +__init__(actions, epsilon, alpha, gamma)
        +getQ(state, action)
        +learnQ(state1, action1, reward, state2)
        +chooseAction(state, return_q)
    }
```

**Key Parameters:**
- `epsilon`: Exploration rate for ε-greedy action selection
- `alpha`: Learning rate for Q-value updates  
- `gamma`: Discount factor for future rewards
- `q`: Dictionary storing Q-values as `(state, action)` pairs

**Action Selection:**
The `chooseAction` method implements ε-greedy exploration with random action selection when Q-values are equal or when exploring.

Sources: [tutorial1/qlearn_mod_random.pyc:1-50]()

### Environment System Architecture

The cellular world environment provides a grid-based simulation framework:

```mermaid
classDiagram
    class World {
        +int width
        +int height
        +list grid
        +list agents
        +int age
        +__init__(width, height, directions, filename)
        +getCell(x, y)
        +getWrappedCell(x, y)
        +reset()
        +makeCell(x, y)
    }
    
    class Agent {
        +World world
        +Cell cell
        +int direction
        +turn(amount)
        +goForward()
        +chooseAction(state, return_q)
        +goTowards(target)
    }
    
    class Cell {
        +World world
        +int x
        +int y
        +list agents
        +getPointInDirection(direction)
    }
    
    World --> Cell
    World --> Agent
    Agent --> Cell
```

**Environment Interface:**
- `World.getCell(x, y)`: Retrieves cell at coordinates
- `Agent.goForward()`: Moves agent forward in current direction
- `Agent.turn(amount)`: Rotates agent by specified amount
- Dynamic `neighbours`/`neighbors` property access for adjacent cells

Sources: [tutorial1/cellular.pyc:1-100]()

## Training Pipeline Components

The training infrastructure uses a consistent pattern across different algorithm implementations:

```mermaid
graph LR
    subgraph "Training Scripts"
        TrainVPG["train_vpg.py"]
        TrainPPO1["train_ppo1.py"] 
        TrainPPO2["train_ppo2.py"]
        TrainDDPG["train_ddpg.py"]
        TrainTRPO["train_trpo.py"]
    end
    
    subgraph "Baselines Integration"
        VPG["baselines.vpg"]
        PPO1["baselines.ppo1"]
        PPO2["baselines.ppo2"] 
        DDPG["baselines.ddpg"]
        TRPO["baselines.trpo"]
    end
    
    subgraph "Evaluation"
        EnjoyVPG["enjoy_vpg.py"]
        EnjoyPPO["enjoy_ppo1.py"]
        EnjoyDDPG["enjoy_ddpg.py"]
        Benchmark["algorithm_benchmark.py"]
    end
    
    TrainVPG --> VPG
    TrainPPO1 --> PPO1
    TrainPPO2 --> PPO2
    TrainDDPG --> DDPG
    TrainTRPO --> TRPO
    
    VPG --> EnjoyVPG
    PPO1 --> EnjoyPPO
    DDPG --> EnjoyDDPG
    
    EnjoyVPG --> Benchmark
    EnjoyPPO --> Benchmark
    EnjoyDDPG --> Benchmark
```

### Algorithm Parameter Specifications

| Algorithm | Learning Rate | Discount Factor | Exploration | Network Architecture |
|-----------|---------------|-----------------|-------------|---------------------|
| Q-Learning | α = 0.1-0.9 | γ = 0.9-0.99 | ε = 0.1-0.3 | Tabular |
| DQN | 1e-4 | 0.99 | ε-decay | MLP/CNN |
| VPG/REINFORCE | 3e-4 | 0.99 | Stochastic | MLP Policy |
| PPO | 3e-4 | 0.99 | Clipped | Actor-Critic |
| DDPG | 1e-3 | 0.99 | Ornstein-Uhlenbeck | Actor-Critic |

Sources: [tutorial11/tex/c76990ee30392ab418de29891d278910.svg](), [tutorial11/tex/8062ab43096502933fcef299185ecec3.svg]()

## Implementation Specifications

### State and Action Representations

**Tabular Methods:**
- States: Discrete coordinates `(x, y)` or custom state tuples
- Actions: Discrete integer indices or direction constants
- Q-table: Dictionary with `(state, action)` keys

**Deep Learning Methods:**
- States: Continuous vectors or image observations
- Actions: Discrete or continuous depending on environment
- Networks: PyTorch/TensorFlow implementations via OpenAI Baselines

### Environment Integration Patterns

**OpenAI Gym Interface:**
```python
env = gym.make('CartPole-v0')
obs = env.reset()
action = agent.act(obs)
obs, reward, done, info = env.step(action)
```

**Custom Environment Interface:**
```python
world = World(width, height, directions=4)
agent = Agent()
agent.cell = world.getCell(x, y) 
reward = agent.goForward()
```

Sources: [tutorial1/cellular.pyc:150-200](), [tutorial1/qlearn_mod_random.pyc:20-40]()