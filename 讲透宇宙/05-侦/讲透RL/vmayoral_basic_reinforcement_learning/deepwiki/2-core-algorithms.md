<!-- source: DeepWiki mcp.deepwiki.com · repo vmayoral/basic_reinforcement_learning · page 2 Core Algorithms · fetched 2026-12-07 -->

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

