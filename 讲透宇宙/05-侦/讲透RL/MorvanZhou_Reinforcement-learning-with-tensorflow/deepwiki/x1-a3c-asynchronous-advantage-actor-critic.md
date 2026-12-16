<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page A3C: Asynchronous Advantage Actor-Critic · fetched 2026-11-13 -->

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

